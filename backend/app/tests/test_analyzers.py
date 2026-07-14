from app.services.scoring import RepositoryScoringSystem

def test_scoring_system_clean_repo():
    # No findings -> all categories should be 100
    scores = RepositoryScoringSystem.calculate_scores([])
    assert scores["security_score"] == 100
    assert scores["maintainability_score"] == 100
    assert scores["quality_score"] == 100
    assert scores["testing_score"] == 100
    assert scores["overall_score"] == 100

def test_scoring_system_vulnerabilities():
    findings = [
        {"category": "security", "severity": "critical"},
        {"category": "security", "severity": "high"},
        {"category": "security", "severity": "medium"},
        {"category": "maintainability", "severity": "low"}
    ]
    scores = RepositoryScoringSystem.calculate_scores(findings)
    # Security: 100 - (15 + 10 + 5) = 70
    assert scores["security_score"] == 70
    # Maintainability: 100 - 2 = 98
    assert scores["maintainability_score"] == 98
    
    # Overall: weighted average
    # 70 * 0.4 + 98 * 0.3 + 100 * 0.2 + 100 * 0.1
    # = 28 + 29.4 + 20 + 10 = 87.4 -> 87
    assert scores["overall_score"] == 87
