import json
from pathlib import Path
from typing import Any, Dict

REQUIRED_TOP_LEVEL_KEYS = ["start_urls", "list_selector", "fields", "output"]

def load_config(path: str) -> Dict[str, Any]:
    p = Path(path)
    data = json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Config root must be an object")
    for k in REQUIRED_TOP_LEVEL_KEYS:
        if k not in data:
            raise ValueError(f"Missing required config key: {k}")
    if not isinstance(data["start_urls"], list) or not data["start_urls"]:
        raise ValueError("start_urls must be a non-empty list")
    if not isinstance(data["fields"], list) or not data["fields"]:
        raise ValueError("fields must be a non-empty list")
    output = data.get("output", {})
    fmt = output.get("format", "csv")
    if fmt not in ("csv", "jsonl"):
        raise ValueError("output.format must be 'csv' or 'jsonl'")
    data.setdefault("user_agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
    data.setdefault("respect_robots", False)
    data.setdefault("delay_seconds", 0.0)
    data.setdefault("request_timeout", 20)
    data.setdefault("pagination", {})
    return data
