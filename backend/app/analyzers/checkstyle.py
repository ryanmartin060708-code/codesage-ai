import subprocess
import xml.etree.ElementTree as ET
import os
import logging
from typing import List, Dict, Any
from app.analyzers.base import BaseAnalyzer
from app.core.config import settings

logger = logging.getLogger(__name__)

class CheckstyleAnalyzer(BaseAnalyzer):
    def analyze(self, repo_path: str) -> List[Dict[str, Any]]:
        findings = []
        java_files = False
        
        # Search for Java files
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            if any(f.endswith('.java') for f in files):
                java_files = True
                break
        
        if not java_files:
            return findings

        # Check if checkstyle.jar exists
        jar_path = settings.CHECKSTYLE_JAR_PATH
        if not os.path.exists(jar_path):
            logger.warning(f"Checkstyle JAR not found at {jar_path}. Skipping Checkstyle analysis.")
            return findings

        # Run Checkstyle using the built-in sun_checks.xml or google_checks.xml configurations.
        # We will use /sun_checks.xml which is embedded in the Checkstyle jar.
        cmd = ["java", "-jar", jar_path, "-c", "/sun_checks.xml", "-f", "xml", repo_path]
        
        try:
            # Checkstyle exits with a non-zero code if it finds style errors, so we run check=False
            result = subprocess.run(cmd, capture_output=True, text=True)
            output = result.stdout.strip()
            
            if not output:
                return findings
            
            # Parse XML output
            try:
                root_element = ET.fromstring(output)
                for file_elem in root_element.findall("file"):
                    full_path = file_elem.get("name", "")
                    filepath = os.path.relpath(full_path, repo_path)
                    
                    for error_elem in file_elem.findall("error"):
                        line_str = error_elem.get("line")
                        line_number = int(line_str) if line_str else None
                        
                        raw_sev = error_elem.get("severity", "info").lower()
                        severity = "low"
                        if raw_sev == "error":
                            severity = "high"
                        elif raw_sev == "warning":
                            severity = "medium"
                            
                        source = error_elem.get("source", "")
                        rule_name = source.split(".")[-1] if "." in source else source
                        
                        # Category mapping based on source package
                        category = "maintainability"
                        if "javadoc" in source.lower():
                            category = "documentation"
                        elif "naming" in source.lower() or "whitespace" in source.lower():
                            category = "readability"
                        elif "design" in source.lower():
                            category = "design"
                        elif "coding" in source.lower():
                            category = "maintainability"
                            
                        findings.append({
                            "filepath": filepath,
                            "line_number": line_number,
                            "category": category,
                            "severity": severity,
                            "analyzer": "static_checkstyle",
                            "problem": f"Checkstyle [{rule_name}]: {error_elem.get('message', '')}",
                            "explanation": f"Java Checkstyle violation of checker source code rules '{source}'.",
                            "recommendation": "Correct code style alignment or refactor code structure to follow standard Java patterns.",
                            "suggested_fix": None
                        })
            except ET.ParseError as pe:
                logger.error(f"Failed to parse Checkstyle XML output: {str(pe)}")
                
        except Exception as e:
            logger.error(f"Error running Checkstyle: {str(e)}")
            
        return findings
