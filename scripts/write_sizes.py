"""Write validation/sizes.json from out/original.json (scripts/measure_original.py)."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
rows = {r["file"]: r for r in json.loads((ROOT / "out" / "original.json").read_text())}
parts = json.loads((ROOT / "validation" / "targets.json").read_text())["parts"]
sizes = {p["slug"]: {k: rows[p["ref"]][k] for k in ("size", "volume")} for p in parts}
(ROOT / "validation" / "sizes.json").write_text(json.dumps(sizes, indent=1) + "\n")
