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
    return parser.parse_args()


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
        f"avg_ms_per_record={metrics['timing']['avg_ms_per_record']}"
    )
    print(f"HTML report: {report['html']}")
    print(f"JSON report: {report['json']}")

    if args.fail_on_risk and summary["fail"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
