from pydantic import BaseModel
from typing import Optional

class ReviewFindingResponse(BaseModel):
    id: int
    review_id: int
    filepath: str
    line_number: Optional[int] = None
    category: str
    severity: str
    analyzer: str
    problem: str
    explanation: str
    recommendation: str
    suggested_fix: Optional[str] = None

    class Config:
        from_attributes = True
