import subprocess
import json
import os
import logging
from typing import List, Dict, Any
from app.analyzers.base import BaseAnalyzer

logger = logging.getLogger(__name__)

class BanditAnalyzer(BaseAnalyzer):
    def analyze(self, repo_path: str) -> List[Dict[str, Any]]:
        findings = []
        
        # Check if there are python files first
        python_files = False
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            if any(f.endswith('.py') for f in files):
                python_files = True
                break
        
        if not python_files:
            return findings

        cmd = ["bandit", "-f", "json", "-r", repo_path]
        try:
            # Bandit returns exit code 1 if issues are found, so we run check=False
            result = subprocess.run(cmd, capture_output=True, text=True)
            output = result.stdout.strip()
            if not output:
                return findings
            
            bandit_data = json.loads(output)
            results = bandit_data.get("results", [])
            for item in results:
                # Severity mapping
                sev = item.get("issue_severity", "LOW").lower()
                severity = "low"
                if sev == "high":
                    severity = "high"
                elif sev == "medium":
                    severity = "medium"
                
                filepath = os.path.relpath(item.get("filename", ""), repo_path)
                
                findings.append({
                    "filepath": filepath,
                    "line_number": item.get("line_number"),
                    "category": "security",
                    "severity": severity,
                    "analyzer": "static_bandit",
                    "problem": f"Bandit [{item.get('test_id')}]: {item.get('issue_text')}",
                    "explanation": f"Security concern found with confidence {item.get('issue_confidence')}.",
                    "recommendation": f"Refer to Bandit test {item.get('test_id')} instructions or documentation link: {item.get('more_info')}",
                    "suggested_fix": item.get("code")
                })
        except Exception as e:
            logger.error(f"Error running Bandit: {str(e)}")
            
        return findings
