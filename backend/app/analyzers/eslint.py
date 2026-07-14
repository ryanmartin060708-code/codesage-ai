import subprocess
import json
import os
import logging
from typing import List, Dict, Any
from app.analyzers.base import BaseAnalyzer

logger = logging.getLogger(__name__)

class EslintAnalyzer(BaseAnalyzer):
    def analyze(self, repo_path: str) -> List[Dict[str, Any]]:
        findings = []
        js_files = False
        
        # Check for Javascript / Typescript files
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            if any(f.endswith(('.js', '.jsx', '.ts', '.tsx')) for f in files):
                js_files = True
                break
        
        if not js_files:
            return findings

        # Run ESLint in JSON format.
        # We run it with npx or directly as 'eslint' if installed globally.
        # To avoid config missing errors in repositories that don't have ESLint set up,
        # we can pass a simple default environment or check if it fails.
        cmd = ["eslint", "-f", "json", "."]
        
        try:
            # Run eslint with repo_path as working directory
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_path)
            output = result.stdout.strip()
            
            # ESLint output might contain npm warnings, locate the JSON array start
            if not output:
                return findings
            
            json_start = output.find("[")
            if json_start == -1:
                return findings
            
            eslint_data = json.loads(output[json_start:])
            
            for file_report in eslint_data:
                full_path = file_report.get("filePath", "")
                filepath = os.path.relpath(full_path, repo_path)
                
                messages = file_report.get("messages", [])
                for msg in messages:
                    # Severity: 1 = warning, 2 = error
                    sev_code = msg.get("severity", 1)
                    severity = "high" if sev_code == 2 else "medium"
                    
                    rule_id = msg.get("ruleId", "unknown")
                    
                    # Category mapping
                    category = "maintainability"
                    if any(term in rule_id for term in ["security", "eval", "unsafe", "csrf", "xss"]):
                        category = "security"
                    elif any(term in rule_id for term in ["complexity", "perf", "loop", "regex"]):
                        category = "performance"
                    elif any(term in rule_id for term in ["camelcase", "naming", "quotes", "semi", "spacing"]):
                        category = "readability"
                    
                    findings.append({
                        "filepath": filepath,
                        "line_number": msg.get("line"),
                        "category": category,
                        "severity": severity,
                        "analyzer": "static_eslint",
                        "problem": f"ESLint [{rule_id}]: {msg.get('message', '')}",
                        "explanation": f"ESLint detected a pattern violation of rule code '{rule_id}'.",
                        "recommendation": "Correct code style alignment or fix logic flow to fulfill ESLint recommendations.",
                        "suggested_fix": msg.get("fix", {}).get("text")
                    })
                    
        except Exception as e:
            logger.error(f"Error running ESLint: {str(e)}")
            
        return findings
