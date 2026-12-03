from app.services.debugger.fix_recommender import recommend_fixes


def test_all_six_bug_patterns_receive_recommendations():
    findings = [
        {"code": "DIV001", "line": 1, "severity": "error"},
        {"code": "SEC001", "line": 2, "severity": "warning"},
        {"code": "SEC002", "line": 3, "severity": "warning"},
        {"code": "BUG001", "line": 4, "severity": "warning"},
        {"code": "BUG002", "line": 5, "severity": "warning"},
        {"code": "BUG003", "line": 6, "severity": "warning"},
    ]

    result = recommend_fixes(findings)

    assert result["status"] == "completed"
    assert result["total_recommendations"] == 6
    assert len(result["recommendations"]) == 6


def test_recommendation_contains_correct_bug_code():
    findings = [{"code": "BUG001", "line": 10}]

    result = recommend_fixes(findings)
    recommendation = result["recommendations"][0]

    assert recommendation["code"] == "BUG001"
    assert recommendation["line"] == 10
    assert "None" in recommendation["example"]


def test_unknown_bug_uses_existing_suggestion():
    findings = [{
        "code": "CUSTOM001",
        "line": 15,
        "suggestion": "Check the input value."
    }]

    result = recommend_fixes(findings)

    assert result["total_recommendations"] == 1
    assert result["recommendations"][0]["recommendation"] == "Check the input value."


def test_empty_findings_return_empty_recommendations():
    result = recommend_fixes([])

    assert result["status"] == "completed"
    assert result["total_recommendations"] == 0
    assert result["recommendations"] == []


def test_bug004_receives_identity_comparison_recommendation():
    result = recommend_fixes([
        {"code": "BUG004", "line": 5, "severity": "warning"}
    ])

    recommendation = result["recommendations"][0]

    assert recommendation["code"] == "BUG004"
    assert "identity" in recommendation["title"].lower()
    assert "==" in recommendation["example"]


def test_bug005_receives_float_comparison_recommendation():
    result = recommend_fixes([
        {"code": "BUG005", "line": 8, "severity": "warning"}
    ])

    recommendation = result["recommendations"][0]

    assert recommendation["code"] == "BUG005"
    assert "floating-point" in recommendation["title"].lower()
    assert "math.isclose" in recommendation["example"]
