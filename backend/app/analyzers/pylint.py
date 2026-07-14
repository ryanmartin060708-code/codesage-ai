import subprocess
import json
import os
import logging
from typing import List, Dict, Any
from app.analyzers.base import BaseAnalyzer

logger = logging.getLogger(__name__)

class PylintAnalyzer(BaseAnalyzer):
    def analyze(self, repo_path: str) -> List[Dict[str, Any]]:
        findings = []
        python_files = []
        
        # Search for Python files
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            for file in files:
                if file.endswith('.py'):
                    python_files.append(os.path.join(root, file))
        
        if not python_files:
            return findings

        # Run Pylint in chunks or all at once (safer to run all if not too many)
        # Limit to first 100 python files for performance
        python_files = python_files[:100]
        
        cmd = ["pylint", "--output-format=json"] + python_files
        try:
            # Pylint exits with non-zero on warnings/errors, so check_output might raise CalledProcessError
            result = subprocess.run(cmd, capture_output=True, text=True)
            output = result.stdout.strip()
            if not output:
                return findings
            
            pylint_data = json.loads(output)
            for item in pylint_data:
                # Resolve severity mapping
                msg_type = item.get("type", "info")
                severity = "info"
                if msg_type in ("fatal", "error"):
                    severity = "high"
                elif msg_type == "warning":
                    severity = "medium"
                elif msg_type in ("convention", "refactor"):
                    severity = "low"
                
                # Resolve category mapping
                category = "maintainability"
                symbol = item.get("symbol", "")
                if "unused" in symbol or "deprecated" in symbol:
                    category = "maintainability"
                elif "performance" in symbol or "loop" in symbol:
                    category = "performance"
                elif "docstring" in symbol or "naming" in symbol or "format" in symbol:
                    category = "readability"
                
                filepath = os.path.relpath(item.get("path", ""), repo_path)
                
                findings.append({
                    "filepath": filepath,
                    "line_number": item.get("line"),
                    "category": category,
                    "severity": severity,
                    "analyzer": "static_pylint",
                    "problem": f"Pylint Rule [{symbol}]: {item.get('message', '')}",
                    "explanation": f"Pylint detected {item.get('message-id')} ({symbol}) in the source code.",
                    "recommendation": "Refactor code to align with standard python PEP 8 coding guidelines.",
                    "suggested_fix": None
                })
        except Exception as e:
            logger.error(f"Error running Pylint: {str(e)}")
            
        return findings
