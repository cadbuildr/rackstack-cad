"""Put the scores of out/iou.json into the README's parts table."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS = [
    ("Y bar, left", "`YBar`", "2", "y-bar-left"),
    ("Y bar, right", '`YBar(side="right")`', "2", "y-bar-right"),
    ("X bar", "`XBar`", "4", "x-bar"),
    ("Main rail", "`MainRail`", "4", "main-rail"),
    ("Side wall, left", "`SideWall`", "1", "side-wall-left"),
    ("Side wall, right", '`SideWall(side="right")`', "1", "side-wall-right"),
    ("Base plate", "`XYPlate`", "2", "xy-plate"),
    ("Feet", "`RackFeet`", "2", "rack-feet"),
    ("Joiner, to stack racks", "`RackJoiner`", "option", "rack-joiner"),
    ("Single foot", "`StackConnectorBottom`", "option", "stack-connector"),
    ("Loose hinge seat", "`HingeModule`", "option", "hinge-module"),
    ("Loose magnet seat, left", '`MagnetModule(side="left")`', "option", "magnet-module-left"),
    ("Loose magnet seat, right", "`MagnetModule`", "option", "magnet-module-right"),
]
iou = {r["slug"]: r["iou"] for r in json.loads((ROOT / "out" / "iou.json").read_text())}
lines = []
for name, cls, count, slug in PARTS:
    scores = " / ".join(f"{iou[f'{slug}-{size}']:.4f}" for size in ("mini", "micro", "nano"))
    lines.append(f"| {name} | {cls} | {count} | {scores} |")
readme = ROOT / "README.md"
head = "| Part | Class | Per rack | IoU mini / micro / nano |\n|---|---|---|---|\n"
text = readme.read_text()
start = text.index(head) + len(head)
end = re.compile(r"\n\n").search(text, start - 1).start()
readme.write_text(text[:start] + "\n".join(lines) + text[end:])
