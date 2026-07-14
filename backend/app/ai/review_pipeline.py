import os
import json
import logging
from typing import List, Dict, Any
from app.core.config import settings
from app.ai.ollama_client import ollama_client
from app.ai.prompts import SYSTEM_PROMPT, SECURITY_REVIEW_PROMPT, CODE_QUALITY_PROMPT

logger = logging.getLogger(__name__)

class AIReviewPipeline:
    # Directories to exclude from analysis
    EXCLUDE_DIRS = {
        "node_modules", "venv", ".venv", "env", ".env", "dist", "build",
        "target", "bin", "obj", ".git", ".github", ".idea", ".vscode",
        "__pycache__", ".pytest_cache", ".mypy_cache"
    }

    # Extensions we support reviewing
    SUPPORTED_EXTENSIONS = {
        ".py", ".java", ".js", ".jsx", ".ts", ".tsx"
    }

    @classmethod
    def run_repository_review(cls, repo_path: str) -> List[Dict[str, Any]]:
        """
        Scans files in repo_path, runs security and quality prompts on Ollama,
        and returns aggregated review findings.
        """
        all_findings = []
        code_files = []

        # Gather files
        for root, dirs, files in os.walk(repo_path):
            # Prune excluded directories in-place to avoid traversing them
            dirs[:] = [d for d in dirs if d not in cls.EXCLUDE_DIRS and not d.startswith('.')]
            
            for file in files:
                _, ext = os.path.splitext(file)
                if ext.lower() in cls.SUPPORTED_EXTENSIONS:
                    code_files.append(os.path.join(root, file))

        # Sort and limit to top 30 files for review performance
        # We prioritize files in src/ or app/ directories
        def file_priority(filepath: str) -> int:
            normalized = filepath.replace('\\', '/')
            if 'src/' in normalized or 'app/' in normalized:
                return 0
            return 1

        code_files.sort(key=lambda x: (file_priority(x), os.path.getsize(x)))
        code_files = code_files[:30]

        logger.info(f"AIReviewPipeline: Scanned {len(code_files)} candidate files for review in {repo_path}")

        for filepath in code_files:
            rel_path = os.path.relpath(filepath, repo_path)
            try:
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    code_content = f.read()
                
                # Skip blank or trivial files
                if len(code_content.strip()) < 20:
                    continue
                
                # Truncate content to 8000 characters if too large, to keep it within typical context limits
                if len(code_content) > 8000:
                    code_content = code_content[:8000] + "\n\n...[TRUNCATED FOR LENGTH]..."

                # 1. Run Security Scan
                sec_prompt = SECURITY_REVIEW_PROMPT.format(filepath=rel_path, code=code_content)
                sec_response = ollama_client.generate(sec_prompt, system=SYSTEM_PROMPT, json_format=True)
                sec_findings = cls._parse_ollama_json(sec_response, rel_path)
                for f in sec_findings:
                    f["analyzer"] = "ai"
                    f["category"] = "security"
                all_findings.extend(sec_findings)

                # 2. Run Code Quality Scan
                qual_prompt = CODE_QUALITY_PROMPT.format(filepath=rel_path, code=code_content)
                qual_response = ollama_client.generate(qual_prompt, system=SYSTEM_PROMPT, json_format=True)
                qual_findings = cls._parse_ollama_json(qual_response, rel_path)
                for f in qual_findings:
                    f["analyzer"] = "ai"
                    # Category should remain what the model chose, or default to maintainability if missing
                    if "category" not in f or f["category"] == "security":
                        f["category"] = "maintainability"
                all_findings.extend(qual_findings)

            except Exception as e:
                logger.error(f"Failed to process file {rel_path} in AI pipeline: {str(e)}")

        return all_findings

    @staticmethod
    def _parse_ollama_json(response_text: str, default_filepath: str) -> List[Dict[str, Any]]:
        """
        Parses Ollama output JSON and normalizes findings list.
        """
        if not response_text or not response_text.strip():
            return []
        
        try:
            # Clean possible LLM wrappers if JSON format had minor syntax issues
            cleaned = response_text.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()
            
            data = json.loads(cleaned)
            findings = data.get("findings", [])
            
            # Normalize findings
            normalized = []
            for f in findings:
                normalized.append({
                    "filepath": f.get("filepath", default_filepath),
                    "line_number": int(f.get("line_number")) if f.get("line_number") is not None else None,
                    "category": f.get("category", "maintainability").lower(),
                    "severity": f.get("severity", "medium").lower(),
                    "problem": f.get("problem", "AI Code Quality Notice"),
                    "explanation": f.get("explanation", "Potential logic concern or styling refactoring."),
                    "recommendation": f.get("recommendation", "Review and format affected code."),
                    "suggested_fix": f.get("suggested_fix", None)
                })
            return normalized
        except Exception as e:
            logger.error(f"Error parsing Ollama JSON output for {default_filepath}: {str(e)}. Raw text: {response_text[:300]}")
            return []
