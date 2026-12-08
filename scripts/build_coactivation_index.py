#!/usr/bin/env python3
"""Derive one compact retrieval index from canonical Symbolic Fast equations."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
def build(root=ROOT):
    records = []
    for path in sorted((root / "taxonomy").rglob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("latex"), str) or not data.get("id"):
            raise ValueError(f"Not an equation: {path}")
        records.append({
            "path": path.relative_to(root).as_posix(),
            "name": data.get("name") or data["id"].replace("_", " "),
            "domain": data.get("domain", ""),
            "description": data.get("description", ""),
            "latex": data["latex"],
            **({"concept_refs": data["concept_refs"]} if data.get("concept_refs") else {}),
        })
    return {"schema": 1, "records": records}

if __name__ == "__main__":
    dest = ROOT / "coactivation-index.json"
    dest.write_text(json.dumps(build(), ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
