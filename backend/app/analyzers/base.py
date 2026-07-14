from abc import ABC, abstractmethod
from typing import List, Dict, Any

class BaseAnalyzer(ABC):
    @abstractmethod
    def analyze(self, repo_path: str) -> List[Dict[str, Any]]:
        """
        Runs the static analyzer tool against the specified local repository path.
        Returns a list of structured findings:
        [
            {
                "filepath": "relative/path/to/file.py",
                "line_number": 10,
                "category": "security" | "maintainability" | "performance" | "readability" | "design",
                "severity": "critical" | "high" | "medium" | "low" | "info",
                "analyzer": "static_...",
                "problem": "Description of issue",
                "explanation": "Why this is an issue",
                "recommendation": "How to resolve this issue",
                "suggested_fix": "Code snippet representation if available"
            }
        ]
        """
        pass
