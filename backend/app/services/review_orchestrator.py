from sqlalchemy.orm import Session
import logging
from datetime import datetime, UTC
from typing import List, Dict, Any

from app.models.repository import Repository
from app.models.review import Review
from app.models.finding import ReviewFinding
from app.repositories.review import review_repo
from app.repositories.repository import repository_repo

# Analyzers
from app.analyzers import (
    PylintAnalyzer,
    BanditAnalyzer,
    EslintAnalyzer,
    CheckstyleAnalyzer,
    SemgrepAnalyzer
)
# AI Engine
from app.ai import AIReviewPipeline, rag_service
# Scoring
from app.services.scoring import RepositoryScoringSystem

logger = logging.getLogger(__name__)

class ReviewOrchestrator:
    @classmethod
    def run_full_review(cls, db: Session, review_id: int) -> Review:
        """
        Orchestrates the entire review flow: static analysis, AI scan, scoring, database updates,
        and RAG indexing.
        """
        review = review_repo.get(db, review_id)
        if not review:
            raise ValueError(f"Review with ID {review_id} not found.")

        repo = repository_repo.get(db, review.repository_id)
        if not repo:
            review.status = "failed"
            db.commit()
            raise ValueError(f"Repository with ID {review.repository_id} not found.")

        review.status = "running"
        db.commit()

        try:
            findings: List[Dict[str, Any]] = []

            # 1. Run Static Analyzers
            logger.info(f"Orchestrator: Starting static analysis for {repo.name} (Lang: {repo.main_language})...")
            
            # Universal Semgrep analyzer
            try:
                semgrep = SemgrepAnalyzer()
                findings.extend(semgrep.analyze(repo.local_path))
            except Exception as e:
                logger.error(f"Semgrep analyzer failed: {str(e)}")

            # Language-specific analyzers
            if repo.main_language == "Python":
                try:
                    pylint = PylintAnalyzer()
                    findings.extend(pylint.analyze(repo.local_path))
                except Exception as e:
                    logger.error(f"Pylint analyzer failed: {str(e)}")

                try:
                    bandit = BanditAnalyzer()
                    findings.extend(bandit.analyze(repo.local_path))
                except Exception as e:
                    logger.error(f"Bandit analyzer failed: {str(e)}")

            elif repo.main_language == "JavaScript":
                try:
                    eslint = EslintAnalyzer()
                    findings.extend(eslint.analyze(repo.local_path))
                except Exception as e:
                    logger.error(f"ESLint analyzer failed: {str(e)}")

            elif repo.main_language == "Java":
                try:
                    checkstyle = CheckstyleAnalyzer()
                    findings.extend(checkstyle.analyze(repo.local_path))
                except Exception as e:
                    logger.error(f"Checkstyle analyzer failed: {str(e)}")

            # 2. Run AI Review Engine
            logger.info(f"Orchestrator: Starting AI code review pipeline for {repo.name}...")
            try:
                ai_findings = AIReviewPipeline.run_repository_review(repo.local_path)
                findings.extend(ai_findings)
            except Exception as e:
                logger.error(f"AI Review pipeline failed: {str(e)}")

            # 3. Calculate Scores
            logger.info("Orchestrator: Calculating repository scores...")
            scores = RepositoryScoringSystem.calculate_scores(findings)
            
            # Update Review object
            review.security_score = scores["security_score"]
            review.maintainability_score = scores["maintainability_score"]
            review.quality_score = scores["quality_score"]
            review.testing_score = scores["testing_score"]
            review.overall_score = scores["overall_score"]

            # 4. Save findings to database
            logger.info(f"Orchestrator: Saving {len(findings)} findings to database...")
            for f in findings:
                finding_data = {
                    "review_id": review.id,
                    "filepath": f.get("filepath"),
                    "line_number": f.get("line_number"),
                    "category": f.get("category"),
                    "severity": f.get("severity"),
                    "analyzer": f.get("analyzer"),
                    "problem": f.get("problem"),
                    "explanation": f.get("explanation"),
                    "recommendation": f.get("recommendation"),
                    "suggested_fix": f.get("suggested_fix")
                }
                review_repo.create_finding(db, finding_in=finding_data)

            # 5. Index code chunks for RAG Chat
            logger.info("Orchestrator: Refreshing repository vector search index in background...")
            try:
                rag_service.index_repository(repo.id, repo.local_path)
            except Exception as e:
                logger.error(f"RAG repository indexing failed: {str(e)}")

            # Finalize review job state
            review.status = "completed"
            repo.last_analyzed_at = datetime.now(UTC)
            db.commit()
            logger.info(f"Orchestrator: Finished full review for {repo.name} successfully.")
            return review

        except Exception as e:
            logger.error(f"Orchestrator: Error running review orchestrator: {str(e)}")
            review.status = "failed"
            db.commit()
            raise e
