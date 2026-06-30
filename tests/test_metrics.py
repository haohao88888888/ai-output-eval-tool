from evaluator.metrics import build_confusion_matrix, build_metrics


def test_confusion_matrix_counts_actual_and_predicted_labels():
    results = [
        {"label": "PASS", "rating": "PASS"},
        {"label": "WARN", "rating": "FAIL"},
        {"label": "FAIL", "rating": "FAIL"},
    ]

    matrix, labeled_count = build_confusion_matrix(results)

    assert labeled_count == 3
    assert matrix["PASS"]["PASS"] == 1
    assert matrix["WARN"]["FAIL"] == 1
    assert matrix["FAIL"]["FAIL"] == 1


def test_build_metrics_returns_accuracy_and_timing():
    results = [
        {"label": "PASS", "rating": "PASS"},
        {"label": "WARN", "rating": "WARN"},
        {"label": "FAIL", "rating": "WARN"},
    ]

    metrics = build_metrics(results, elapsed_seconds=0.03)

    assert metrics["accuracy"] == 0.6667
    assert metrics["per_label"]["WARN"]["precision"] == 0.5
    assert metrics["per_label"]["WARN"]["f1"] == 0.6667
    assert metrics["macro_f1"] == 0.5556
    assert metrics["timing"]["total_records"] == 3
    assert metrics["timing"]["avg_ms_per_record"] == 10.0
