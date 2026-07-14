from typing import List, Dict, Any

class RepositoryScoringSystem:
    @staticmethod
    def calculate_scores(findings: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Calculates scores from 0-100 based on the severity and category of findings.
        Returns a dictionary containing:
        - security_score
        - maintainability_score
        - quality_score
        - testing_score
        - overall_score
        """
        # Baseline scores
        security = 100.0
        maintainability = 100.0
        quality = 100.0
        testing = 100.0

        # Severity weights
        deductions = {
            "critical": 15.0,
            "high": 10.0,
            "medium": 5.0,
            "low": 2.0,
            "info": 0.0
        }

        for finding in findings:
            category = finding.get("category", "maintainability").lower()
            severity = finding.get("severity", "medium").lower()
            
            deduction = deductions.get(severity, 5.0)

            if category == "security":
                security -= deduction
            elif category == "testing":
                testing -= deduction
            elif category in ("maintainability", "solid", "design"):
                maintainability -= deduction
            elif category in ("performance", "readability", "documentation"):
                quality -= deduction
            else:
                maintainability -= deduction

        # Clamping scores between 0 and 100
        sec_score = max(0, min(100, int(security)))
        maint_score = max(0, min(100, int(maintainability)))
        qual_score = max(0, min(100, int(quality)))
        test_score = max(0, min(100, int(testing)))

        # Weighted overall score
        # Security is prioritized at 40%, Maintainability 30%, Quality 20%, Testing 10%
        overall = (
            (sec_score * 0.40) +
            (maint_score * 0.30) +
            (qual_score * 0.20) +
            (test_score * 0.10)
        )
        overall_score = max(0, min(100, int(overall)))

        return {
            "security_score": sec_score,
            "maintainability_score": maint_score,
            "quality_score": qual_score,
            "testing_score": test_score,
            "overall_score": overall_score
        }
