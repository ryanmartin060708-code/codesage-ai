import subprocess
import json
import os
import logging
from typing import List, Dict, Any
from app.analyzers.base import BaseAnalyzer

logger = logging.getLogger(__name__)

class SemgrepAnalyzer(BaseAnalyzer):
    def analyze(self, repo_path: str) -> List[Dict[str, Any]]:
        findings = []

        # Run semgrep scan with auto-generated/downloaded rules or basic OWASP rules.
        # We invoke: semgrep scan --json --quiet --config auto
        # 'auto' fetches rules automatically or uses local fallback if offline.
        # We can fallback to '--config=p/security' or '--config=p/owasp' or simple rules.
        cmd = ["semgrep", "scan", "--json", "--quiet", "--config=auto"]
        
        try:
            # Semgrep exits 0 normally, or non-zero on rule matches depending on config. Run check=False.
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_path)
            output = result.stdout.strip()
            
            if not output:
                return findings
            
            # Locate JSON start if any prefix warnings exist
            json_start = output.find("{")
            if json_start == -1:
                return findings
            
            semgrep_data = json.loads(output[json_start:])
            results = semgrep_data.get("results", [])
            
            for item in results:
                filepath = item.get("path", "")
                
                # Retrieve line number
                start_obj = item.get("start", {})
                line_number = start_obj.get("line")
                
                extra = item.get("extra", {})
                message = extra.get("message", "Semgrep policy violation.")
                
                # Severity mapping
                raw_sev = extra.get("severity", "INFO").upper()
                severity = "low"
                if raw_sev == "ERROR":
                    severity = "high"
                elif raw_sev == "WARNING":
                    severity = "medium"
                
                # Category mapping
                metadata = extra.get("metadata", {})
                meta_category = metadata.get("category", "security").lower()
                
                category = "security"
                if meta_category in ("performance", "efficiency"):
                    category = "performance"
                elif meta_category in ("correctness", "maintainability", "reliability"):
                    category = "maintainability"
                elif meta_category in ("style", "readability"):
                    category = "readability"
                
                rule_id = item.get("check_id", "semgrep-rule")
                
                findings.append({
                    "filepath": filepath,
                    "line_number": line_number,
                    "category": category,
                    "severity": severity,
                    "analyzer": "static_semgrep",
                    "problem": f"Semgrep [{rule_id}]: {message}",
                    "explanation": f"Semgrep pattern matching detected code violating safety policy rule '{rule_id}'.",
                    "recommendation": f"Inspect matches in {filepath}:{line_number} and apply secure coding practices.",
                    "suggested_fix": extra.get("lines", None)
                })
        except Exception as e:
            logger.error(f"Error running Semgrep: {str(e)}")
            
        return findings
