import os
import shutil
from urllib.parse import urlparse
from git import Repo
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

class RepositoryCloner:
    @staticmethod
    def get_repo_name_from_url(url: str) -> str:
        # Parse owner and repo name from url
        # Support both HTTP/HTTPS and SSH urls
        if url.startswith("git@"):
            path = url.split(":")[-1]
        else:
            parsed = urlparse(url)
            path = parsed.path
        
        # Remove trailing .git if present
        if path.endswith(".git"):
            path = path[:-4]
        
        path = path.strip("/")
        parts = path.split("/")
        if len(parts) >= 2:
            return f"{parts[-2]}_{parts[-1]}"
        elif len(parts) == 1:
            return parts[0]
        return "temp_repo"

    @classmethod
    def clone(cls, url: str, owner_id: int) -> dict:
        repo_name = cls.get_repo_name_from_url(url)
        target_dir = os.path.join(settings.REPOS_DIR, str(owner_id), repo_name)
        
        # Ensure path is clean and safe
        os.makedirs(os.path.dirname(target_dir), exist_ok=True)

        try:
            if os.path.exists(target_dir):
                logger.info(f"Repository already cloned in {target_dir}. Pulling latest...")
                repo = Repo(target_dir)
                origin = repo.remotes.origin
                origin.pull()
            else:
                logger.info(f"Cloning {url} into {target_dir}...")
                repo = Repo.clone_from(url, target_dir)
            
            # Fetch default branch
            default_branch = "main"
            try:
                default_branch = repo.active_branch.name
            except Exception:
                # If detached HEAD, look at remote active branch
                for ref in repo.remotes.origin.refs:
                    if ref.name == "origin/HEAD":
                        default_branch = ref.is_valid() and ref.commit.name
            
            # Detect primary language
            main_language = cls.detect_language(target_dir)
            
            return {
                "local_path": target_dir,
                "name": repo_name,
                "main_language": main_language,
                "default_branch": default_branch,
                "commit_id": repo.head.commit.hexsha
            }
        except Exception as e:
            logger.error(f"Failed to clone/pull repository: {str(e)}")
            raise e

    @staticmethod
    def detect_language(directory: str) -> str:
        # Count extensions to estimate primary language
        ext_map = {
            ".py": "Python",
            ".java": "Java",
            ".js": "JavaScript",
            ".jsx": "JavaScript",
            ".ts": "JavaScript",
            ".tsx": "JavaScript",
            ".go": "Go",
            ".cpp": "C++",
            ".c": "C",
            ".h": "C/C++",
            ".cs": "C#",
            ".rb": "Ruby",
            ".php": "PHP",
            ".rs": "Rust"
        }
        
        counts = {}
        for root, dirs, files in os.walk(directory):
            # Ignore hidden files/dirs (like .git)
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            for file in files:
                _, ext = os.path.splitext(file)
                ext = ext.lower()
                if ext in ext_map:
                    lang = ext_map[ext]
                    counts[lang] = counts.get(lang, 0) + 1
        
        if not counts:
            return "Unknown"
        
        # Return the language with the highest file count
        return max(counts, key=counts.get)
