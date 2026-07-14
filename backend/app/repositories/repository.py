from typing import List
from sqlalchemy.orm import Session
from app.models.repository import Repository
from app.repositories.base import BaseRepository

class RepositoryRepository(BaseRepository[Repository]):
    def get_multi_by_owner(
        self, db: Session, *, owner_id: int, skip: int = 0, limit: int = 100
    ) -> List[Repository]:
        return (
            db.query(Repository)
            .filter(Repository.owner_id == owner_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

repository_repo = RepositoryRepository(Repository)
