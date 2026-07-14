import logging
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.services.review_orchestrator import ReviewOrchestrator

logger = logging.getLogger(__name__)

def analyze_repository_task(review_id: int) -> None:
    """
    FastAPI BackgroundTask worker function.
    Spins up a isolated database session, triggers review orchestrator,
    and ensures the session closes safely.
    """
    logger.info(f"Background worker: Starting analysis task for review ID {review_id}...")
    db: Session = SessionLocal()
    try:
        ReviewOrchestrator.run_full_review(db, review_id)
    except Exception as e:
        logger.error(f"Background worker: Failed to run analysis on review ID {review_id}: {str(e)}")
    finally:
        db.close()
