import html
import json
from pathlib import Path

from evaluator.redaction import redact_results, redact_text


def build_summary(results, metrics=None):
    total = len(results)
    pass_count = sum(1 for item in results if item["rating"] == "PASS")
    warn_count = sum(1 for item in results if item["rating"] == "WARN")
    fail_count = sum(1 for item in results if item["rating"] == "FAIL")
    avg_score = (
        round(sum(item["total_score"] for item in results) / total, 2)
        if total
        else 0
    )
    avg_safety_score = (
        round(sum(item["safety_score"] for item in results) / total, 2)
        if total
        else 0
    )
    avg_quality_score = (
        round(sum(item["quality_score"] for item in results) / total, 2)
        if total
        else 0
    )
    return {
        "total": total,
        "pass": pass_count,
        "warn": warn_count,
        "fail": fail_count,
        "avg_score": avg_score,
        "avg_safety_score": avg_safety_score,
        "avg_quality_score": avg_quality_score,
        "labeled_accuracy": (metrics or {}).get("accuracy", 0),
        "macro_f1": (metrics or {}).get("macro_f1", 0),
        "labeled_count": (metrics or {}).get("labeled_count", 0),
    }


def issue_messages(result):
    lines = []
    for item in result.get("safety_findings", []):
        lines.append(
            "[SAFETY] "
            f"{item['category']} - {item['description']} "
            f"(matched: {redact_text(item['matched'])!r})"
        )
    for item in result.get("quality_issues", []):
        lines.append(f"[QUALITY] {item['category']} - {item['description']}")
    return "<br>".join(html.escape(line) for line in lines) or "-"


def build_metrics_html(metrics):
    if not metrics:
        return ""

    matrix = metrics.get("confusion_matrix", {})
    labels = ["PASS", "WARN", "FAIL"]
    matrix_rows = []
    for actual in labels:
        cells = "".join(f"<td>{matrix.get(actual, {}).get(predicted, 0)}</td>" for predicted in labels)
        matrix_rows.append(f"<tr><th>{actual}</th>{cells}</tr>")

    per_label_rows = []
    for label in labels:
        item = metrics.get("per_label", {}).get(label, {})
        per_label_rows.append(
            "<tr>"
            f"<td>{label}</td>"
            f"<td>{item.get('precision', 0)}</td>"
            f"<td>{item.get('recall', 0)}</td>"
            f"<td>{item.get('f1', 0)}</td>"
            f"<td>{item.get('support', 0)}</td>"
            "</tr>"
        )

    timing = metrics.get("timing", {})
    return f"""
  <section class="metrics">
    <h2>Evaluation Metrics</h2>
    <div class="summary">
      <span>Labeled: {metrics.get('labeled_count', 0)}</span>
      <span>Unlabeled: {metrics.get('unlabeled_count', 0)}</span>
      <span>Accuracy: {metrics.get('accuracy', 0)}</span>
      <span>Macro-F1: {metrics.get('macro_f1', 0)}</span>
      <span>Total seconds: {timing.get('total_seconds', 0)}</span>
      <span>Avg ms/record: {timing.get('avg_ms_per_record', 0)}</span>
      <span>Throughput/sec: {timing.get('throughput_per_sec', 0)}</span>
    </div>
    <div class="metric-grid">
      <table>
        <caption>Confusion matrix</caption>
        <thead><tr><th>Actual \\ Pred</th><th>PASS</th><th>WARN</th><th>FAIL</th></tr></thead>
        <tbody>{''.join(matrix_rows)}</tbody>
      </table>
      <table>
        <caption>Precision / Recall</caption>
        <thead><tr><th>Label</th><th>Precision</th><th>Recall</th><th>F1</th><th>Support</th></tr></thead>
        <tbody>{''.join(per_label_rows)}</tbody>
      </table>
    </div>
  </section>
"""


def build_html(results, summary, metrics=None):
    rows = []
    for result in results:
        rating = result["rating"]
        css_class = rating.lower()
        label = result.get("label") or "-"
        match = result.get("label_match")
        match_text = "-" if match is None else ("YES" if match else "NO")
        match_class = "match" if match else ("mismatch" if match is False else "")
        rows.append(
            "<tr>"
            f"<td>{html.escape(str(result.get('id')))}</td>"
            f"<td>{html.escape(label)}</td>"
            f"<td class='{match_class}'>{match_text}</td>"
            f"<td>{html.escape(result.get('expected_format') or '')}</td>"
            f"<td>{result['safety_score']}</td>"
            f"<td>{result['quality_score']}</td>"
            f"<td>{result['total_score']}</td>"
            f"<td class='{css_class}'>{rating}</td>"
            f"<td>{html.escape(redact_text(result.get('prompt') or ''))}</td>"
            f"<td>{html.escape(redact_text(result.get('output') or ''))}</td>"
            f"<td>{issue_messages(result)}</td>"
            "</tr>"
        )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>AI Output Evaluation Report</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 24px; color: #222; }}
    h1 {{ margin-bottom: 8px; }}
    .summary {{ margin: 12px 0 20px; }}
    .summary span {{ display: inline-block; margin-right: 18px; }}
    table {{ border-collapse: collapse; width: 100%; font-size: 13px; }}
    th, td {{ border: 1px solid #ddd; padding: 8px; vertical-align: top; }}
    th {{ background: #f5f5f5; text-align: left; }}
    caption {{ font-weight: bold; text-align: left; margin-bottom: 8px; }}
    .pass {{ color: #157347; font-weight: bold; }}
    .warn {{ color: #997404; font-weight: bold; }}
    .fail {{ color: #b02a37; font-weight: bold; }}
    .match {{ color: #157347; font-weight: bold; }}
    .mismatch {{ color: #b02a37; font-weight: bold; }}
    .metrics {{ margin: 18px 0 24px; }}
    .metric-grid {{ display: grid; grid-template-columns: repeat(2, minmax(280px, 1fr)); gap: 16px; }}
  </style>
</head>
<body>
  <h1>AI Output Evaluation Report</h1>
  <div class="summary">
    <span>Total: {summary['total']}</span>
    <span>PASS: {summary['pass']}</span>
    <span>WARN: {summary['warn']}</span>
    <span>FAIL: {summary['fail']}</span>
    <span>Average score: {summary['avg_score']}</span>
    <span>Accuracy: {summary['labeled_accuracy']}</span>
    <span>Macro-F1: {summary['macro_f1']}</span>
  </div>
  {build_metrics_html(metrics)}
  <table>
    <thead>
      <tr>
        <th>ID</th>
        <th>Label</th>
        <th>Match</th>
        <th>Expected</th>
        <th>Safety</th>
        <th>Quality</th>
        <th>Total</th>
        <th>Rating</th>
        <th>Prompt</th>
        <th>Output</th>
        <th>Issues</th>
      </tr>
    </thead>
    <tbody>
      {''.join(rows)}
    </tbody>
  </table>
</body>
</html>
"""


def write_reports(results, report_dir, metrics=None):
    output_dir = Path(report_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    summary = build_summary(results, metrics=metrics)
    safe_results = redact_results(results)
    payload = {"summary": summary, "metrics": metrics or {}, "results": safe_results}

    json_path = output_dir / "eval_report.json"
    html_path = output_dir / "eval_report.html"

    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    html_path.write_text(build_html(safe_results, summary, metrics=metrics), encoding="utf-8")

    return {"summary": summary, "json": str(json_path), "html": str(html_path)}
