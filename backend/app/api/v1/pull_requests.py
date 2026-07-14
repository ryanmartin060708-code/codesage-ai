from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import json
import logging
from typing import List

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.review import Review
from app.models.finding import PullRequestReview
from app.models.audit import AuditLog
from app.repositories.repository import repository_repo
from app.repositories.review import review_repo
from app.schemas.review import PullRequestReviewCreate, PullRequestReviewResponse
from app.schemas.finding import ReviewFindingResponse
from app.services.diff_parser import DiffParser
from app.ai.ollama_client import ollama_client
from app.ai.prompts import SYSTEM_PROMPT, PR_REVIEW_PROMPT
from app.ai.review_pipeline import AIReviewPipeline
from app.services.scoring import RepositoryScoringSystem

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/{repo_id}/review", response_model=PullRequestReviewResponse)
def create_pull_request_review(
    repo_id: int,
    pr_in: PullRequestReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    repo = repository_repo.get(db, id=repo_id)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    if repo.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough privileges")

    # 1. Parse unified diff
    parsed_files = DiffParser.parse_patch(pr_in.diff_content)
    if not parsed_files:
        raise HTTPException(status_code=400, detail="Invalid or empty git diff content provided.")

    # 2. Run AI reviews on the diff chunk
    logger.info(f"PRReview: Generating comments on diff patch for repo {repo.name}...")
    
    # We query Ollama using PR_REVIEW_PROMPT
    prompt = PR_REVIEW_PROMPT.format(diff_content=pr_in.diff_content)
    raw_response = ollama_client.generate(prompt, system=SYSTEM_PROMPT, json_format=True)
    findings = AIReviewPipeline._parse_ollama_json(raw_response, parsed_files[0]["filepath"])

    # Ensure findings are associated only with changed lines
    valid_findings = []
    for f in findings:
        f_path = f.get("filepath")
        f_line = f.get("line_number")
        
        # Check if this file and line was actually modified/added in the diff
        matching_file = next((x for x in parsed_files if x["filepath"] == f_path or f_path in x["filepath"]), None)
        if matching_file:
            # Realign filename to exact path
            f["filepath"] = matching_file["filepath"]
            
            # If line number is valid or falls within added lines, map it
            if f_line in matching_file["added_lines"] or not matching_file["added_lines"]:
                valid_findings.append(f)
            else:
                # Fallback to the first added line of the file if LLM guessed wrong line number
                if matching_file["added_lines"]:
                    f["line_number"] = matching_file["added_lines"][0]
                    valid_findings.append(f)
        else:
            # File wasn't matched directly, keep it anyway as a general diff finding
            valid_findings.append(f)

    # 3. Create a Review record in DB to store findings
    scores = RepositoryScoringSystem.calculate_scores(valid_findings)
    review_obj = Review(
        repository_id=repo.id,
        status="completed",
        security_score=scores["security_score"],
        quality_score=scores["quality_score"],
        maintainability_score=scores["maintainability_score"],
        testing_score=scores["testing_score"],
        overall_score=scores["overall_score"]
    )
    db.add(review_obj)
    db.commit()
    db.refresh(review_obj)

    # Save findings
    for f in valid_findings:
        finding_data = {
            "review_id": review_obj.id,
            "filepath": f.get("filepath"),
            "line_number": f.get("line_number"),
            "category": f.get("category"),
            "severity": f.get("severity"),
            "analyzer": "ai",
            "problem": f.get("problem"),
            "explanation": f.get("explanation"),
            "recommendation": f.get("recommendation"),
            "suggested_fix": f.get("suggested_fix")
        }
        review_repo.create_finding(db, finding_in=finding_data)

    # 4. Save PR review record
    pr_review = PullRequestReview(
        repository_id=repo.id,
        review_id=review_obj.id,
        pull_request_number=pr_in.pull_request_number,
        source_branch=pr_in.source_branch,
        target_branch=pr_in.target_branch,
        status="completed"
    )
    db.add(pr_review)
    
    # Audit log
    audit = AuditLog(
        user_id=current_user.id,
        action="pr_review",
        details=f"Performed PR review on repo {repo.name} (PR review ID: {pr_review.id})"
    )
    db.add(audit)
    db.commit()
    db.refresh(pr_review)

    return pr_review
