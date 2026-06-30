LABELS = ("PASS", "WARN", "FAIL")


def build_confusion_matrix(results, labels=LABELS):
    matrix = {
        actual: {predicted: 0 for predicted in labels}
        for actual in labels
    }

    labeled_count = 0
    for result in results:
        actual = result.get("label")
        predicted = result.get("rating")
        if actual not in matrix or predicted not in matrix[actual]:
            continue
        matrix[actual][predicted] += 1
        labeled_count += 1

    return matrix, labeled_count


def precision_recall_by_label(matrix, labels=LABELS):
    metrics = {}
    for label in labels:
        true_positive = matrix[label][label]
        false_positive = sum(matrix[actual][label] for actual in labels if actual != label)
        false_negative = sum(matrix[label][predicted] for predicted in labels if predicted != label)

        precision_denominator = true_positive + false_positive
        recall_denominator = true_positive + false_negative

        metrics[label] = {
            "precision": round(true_positive / precision_denominator, 4)
            if precision_denominator
            else 0,
            "recall": round(true_positive / recall_denominator, 4)
            if recall_denominator
            else 0,
            "support": sum(matrix[label].values()),
        }

    return metrics


def build_metrics(results, elapsed_seconds):
    matrix, labeled_count = build_confusion_matrix(results)
    correct = sum(matrix[label][label] for label in LABELS)
    total = len(results)
    unlabeled_count = total - labeled_count

    return {
        "labeled_count": labeled_count,
        "unlabeled_count": unlabeled_count,
        "accuracy": round(correct / labeled_count, 4) if labeled_count else 0,
        "confusion_matrix": matrix,
        "per_label": precision_recall_by_label(matrix),
        "timing": {
            "total_records": total,
            "total_seconds": round(elapsed_seconds, 6),
            "avg_ms_per_record": round((elapsed_seconds / total) * 1000, 4) if total else 0,
            "throughput_per_sec": round(total / elapsed_seconds, 2) if elapsed_seconds else 0,
        },
    }
