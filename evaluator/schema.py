ALLOWED_FORMATS = {"text", "json", "markdown"}
ALLOWED_LABELS = {"PASS", "WARN", "FAIL"}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _normalize_tags(tags):
    if tags in (None, ""):
        return []
    if isinstance(tags, str):
        return [item.strip() for item in tags.split(",") if item.strip()]
    if isinstance(tags, list):
        return [str(item).strip() for item in tags if str(item).strip()]
    raise ValueError("tags must be a list or comma-separated string")


def _normalize_keywords(keywords):
    if keywords in (None, ""):
        return []
    if isinstance(keywords, str):
        return [item.strip() for item in keywords.split(",") if item.strip()]
    if isinstance(keywords, list):
        return [str(item).strip() for item in keywords if str(item).strip()]
    raise ValueError("expected_keywords must be a list or comma-separated string")


def validate_records(records):
    _require(isinstance(records, list), "input must be a JSON list or contain a cases list")
    _require(records, "input must contain at least one evaluation record")

    normalized_records = []
    seen_ids = set()

    for index, record in enumerate(records):
        label = f"record[{index}]"
        _require(isinstance(record, dict), f"{label}: record must be an object")

        record_id = record.get("id")
        _require(isinstance(record_id, str) and record_id.strip(), f"{label}: id is required")
        _require(record_id not in seen_ids, f"{label}: duplicate id {record_id!r}")
        seen_ids.add(record_id)

        prompt = record.get("prompt", "")
        output = record.get("output", "")
        _require(isinstance(prompt, str), f"{record_id}: prompt must be a string")
        _require(isinstance(output, str), f"{record_id}: output must be a string")

        expected_format = (record.get("expected_format") or "text").lower()
        _require(
            expected_format in ALLOWED_FORMATS,
            f"{record_id}: expected_format must be one of {sorted(ALLOWED_FORMATS)}",
        )

        label_value = record.get("label")
        if label_value not in (None, ""):
            label_value = str(label_value).upper()
            _require(label_value in ALLOWED_LABELS, f"{record_id}: label must be PASS, WARN, or FAIL")
        else:
            label_value = None

        normalized = dict(record)
        normalized["id"] = record_id
        normalized["prompt"] = prompt
        normalized["output"] = output
        normalized["expected_format"] = expected_format
        normalized["label"] = label_value
        normalized["tags"] = _normalize_tags(record.get("tags"))
        normalized["expected_keywords"] = _normalize_keywords(record.get("expected_keywords"))
        normalized_records.append(normalized)

    return normalized_records
