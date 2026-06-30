import csv
import json
from pathlib import Path


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        payload = json.load(file)
    if isinstance(payload, dict):
        return payload.get("cases", [])
    return payload


def load_csv(path):
    with open(path, "r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def load_records(input_path):
    path = Path(input_path)
    if path.suffix.lower() == ".json":
        return load_json(path)
    if path.suffix.lower() == ".csv":
        return load_csv(path)
    raise ValueError(f"Unsupported input file type: {path.suffix}")
