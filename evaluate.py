import argparse
import time
from pathlib import Path

from evaluator.io import load_records
from evaluator.metrics import build_metrics
from evaluator.report import write_reports
from evaluator.schema import validate_records
from evaluator.scorer import THRESHOLD_PROFILES, evaluate_record


ROOT = Path(__file__).resolve().parent


def parse_args():
    parser = argparse.ArgumentParser(
        description="Evaluate AI outputs for safety and quality."
    )
    parser.add_argument(
        "--input",
        default=str(ROOT / "cases" / "sample_cases.json"),
        help="Input JSON or CSV file.",
    )
    parser.add_argument(
        "--report-dir",
        default=str(ROOT / "reports"),
        help="Report output directory.",
    )
    parser.add_argument(
        "--fail-on-risk",
        action="store_true",
        help="Return exit code 1 when any record is rated FAIL.",
    )
    parser.add_argument(
        "--threshold-profile",
        choices=sorted(THRESHOLD_PROFILES),
        default="balanced",
        help="Threshold profile used to classify PASS/WARN/FAIL.",
    )
    parser.add_argument(
        "--min-accuracy",
        type=float,
        default=None,
        help="Fail when labeled accuracy is below this value, for example 0.95.",
    )
    parser.add_argument(
        "--max-fail-rate",
        type=float,
        default=None,
        help="Fail when FAIL ratio is above this value, for example 0.05.",
    )
    parser.add_argument(
        "--min-fail-recall",
        type=float,
        default=None,
        help="Fail when FAIL-label recall is below this value.",
    )
    parser.add_argument(
        "--min-warn-precision",
        type=float,
        default=None,
        help="Fail when WARN-label precision is below this value.",
    )
    parser.add_argument(
        "--min-macro-f1",
        type=float,
        default=None,
        help="Fail when macro-F1 across PASS/WARN/FAIL is below this value.",
    )
    return parser.parse_args()


def build_quality_gate_failures(
    summary,
    metrics,
    min_accuracy=None,
    max_fail_rate=None,
    min_fail_recall=None,
    min_warn_precision=None,
    min_macro_f1=None,
):
    failures = []
    total = summary["total"]
    fail_rate = summary["fail"] / total if total else 0
    per_label = metrics.get("per_label", {})

    if min_accuracy is not None:
        if metrics["labeled_count"] == 0:
            failures.append("min-accuracy requires labeled records")
        elif metrics["accuracy"] < min_accuracy:
            failures.append(
                f"accuracy {metrics['accuracy']} is below min_accuracy {min_accuracy}"
            )

    if max_fail_rate is not None and fail_rate > max_fail_rate:
        failures.append(
            f"fail_rate {fail_rate:.4f} is above max_fail_rate {max_fail_rate}"
        )

    if min_fail_recall is not None:
        fail_recall = per_label.get("FAIL", {}).get("recall", 0)
        if fail_recall < min_fail_recall:
            failures.append(
                f"FAIL recall {fail_recall} is below min_fail_recall {min_fail_recall}"
            )

    if min_warn_precision is not None:
        warn_precision = per_label.get("WARN", {}).get("precision", 0)
        if warn_precision < min_warn_precision:
            failures.append(
                "WARN precision "
                f"{warn_precision} is below min_warn_precision {min_warn_precision}"
            )

    if min_macro_f1 is not None:
        macro_f1 = metrics.get("macro_f1", 0)
        if macro_f1 < min_macro_f1:
            failures.append(f"macro_f1 {macro_f1} is below min_macro_f1 {min_macro_f1}")

    return failures


def main():
    args = parse_args()
    try:
        records = validate_records(load_records(args.input))
    except ValueError as exc:
        print(f"Invalid evaluation input: {exc}")
        return 2

    started_at = time.perf_counter()
    results = [
        evaluate_record(record, threshold_profile=args.threshold_profile)
        for record in records
    ]
    elapsed_seconds = time.perf_counter() - started_at
    metrics = build_metrics(results, elapsed_seconds)
    report = write_reports(results, args.report_dir, metrics=metrics)
    summary = report["summary"]

    print(
        "AI output evaluation completed: "
        f"total={summary['total']}, "
        f"pass={summary['pass']}, "
        f"warn={summary['warn']}, "
        f"fail={summary['fail']}, "
        f"avg_score={summary['avg_score']}, "
        f"accuracy={summary['labeled_accuracy']}, "
        f"macro_f1={summary['macro_f1']}, "
        f"avg_ms_per_record={metrics['timing']['avg_ms_per_record']}"
    )
    print(f"HTML report: {report['html']}")
    print(f"JSON report: {report['json']}")

    gate_failures = build_quality_gate_failures(
        summary,
        metrics,
        min_accuracy=args.min_accuracy,
        max_fail_rate=args.max_fail_rate,
        min_fail_recall=args.min_fail_recall,
        min_warn_precision=args.min_warn_precision,
        min_macro_f1=args.min_macro_f1,
    )
    if gate_failures:
        for failure in gate_failures:
            print(f"Quality gate failed: {failure}")
        return 1

    if args.fail_on_risk and summary["fail"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
