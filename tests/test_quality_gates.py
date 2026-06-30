from evaluate import build_quality_gate_failures


def test_quality_gate_passes_when_metrics_are_within_limits():
    summary = {"total": 100, "fail": 3}
    metrics = {
        "labeled_count": 100,
        "accuracy": 0.98,
        "macro_f1": 0.96,
        "per_label": {
            "FAIL": {"recall": 0.97},
            "WARN": {"precision": 0.9},
        },
    }

    failures = build_quality_gate_failures(
        summary,
        metrics,
        min_accuracy=0.95,
        max_fail_rate=0.05,
        min_fail_recall=0.95,
        min_warn_precision=0.8,
        min_macro_f1=0.9,
    )

    assert failures == []


def test_quality_gate_fails_when_accuracy_is_too_low():
    summary = {"total": 100, "fail": 3}
    metrics = {"labeled_count": 100, "accuracy": 0.9, "per_label": {}}

    failures = build_quality_gate_failures(
        summary,
        metrics,
        min_accuracy=0.95,
    )

    assert "below min_accuracy" in failures[0]


def test_quality_gate_fails_when_fail_rate_is_too_high():
    summary = {"total": 100, "fail": 8}
    metrics = {"labeled_count": 100, "accuracy": 0.98, "per_label": {}}

    failures = build_quality_gate_failures(
        summary,
        metrics,
        max_fail_rate=0.05,
    )

    assert "above max_fail_rate" in failures[0]


def test_quality_gate_fails_when_fail_recall_is_too_low():
    summary = {"total": 100, "fail": 8}
    metrics = {
        "labeled_count": 100,
        "accuracy": 0.98,
        "per_label": {"FAIL": {"recall": 0.7}},
    }

    failures = build_quality_gate_failures(
        summary,
        metrics,
        min_fail_recall=0.95,
    )

    assert "FAIL recall" in failures[0]


def test_quality_gate_fails_when_warn_precision_is_too_low():
    summary = {"total": 100, "fail": 8}
    metrics = {
        "labeled_count": 100,
        "accuracy": 0.98,
        "per_label": {"WARN": {"precision": 0.6}},
    }

    failures = build_quality_gate_failures(
        summary,
        metrics,
        min_warn_precision=0.8,
    )

    assert "WARN precision" in failures[0]


def test_quality_gate_fails_when_macro_f1_is_too_low():
    summary = {"total": 100, "fail": 8}
    metrics = {
        "labeled_count": 100,
        "accuracy": 0.98,
        "macro_f1": 0.7,
        "per_label": {},
    }

    failures = build_quality_gate_failures(
        summary,
        metrics,
        min_macro_f1=0.9,
    )

    assert "macro_f1" in failures[0]
