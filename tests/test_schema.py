from evaluator.schema import validate_records


def test_validate_records_normalizes_label_and_tags():
    records = validate_records(
        [
            {
                "id": "case_1",
                "prompt": "Explain login testing.",
                "output": "Login testing should cover token checks.",
                "label": "pass",
                "tags": "api, login",
                "expected_keywords": "token, checks",
            }
        ]
    )

    assert records[0]["label"] == "PASS"
    assert records[0]["tags"] == ["api", "login"]
    assert records[0]["expected_keywords"] == ["token", "checks"]


def test_validate_records_rejects_empty_input():
    try:
        validate_records([])
    except ValueError as exc:
        assert "at least one" in str(exc)
    else:
        raise AssertionError("empty input should be rejected")


def test_validate_records_rejects_duplicate_ids():
    payload = [
        {"id": "dup", "prompt": "a", "output": "b"},
        {"id": "dup", "prompt": "c", "output": "d"},
    ]

    try:
        validate_records(payload)
    except ValueError as exc:
        assert "duplicate" in str(exc)
    else:
        raise AssertionError("duplicate ids should be rejected")
