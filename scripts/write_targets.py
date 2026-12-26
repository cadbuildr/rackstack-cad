"""Write validation/targets.json: every published mesh and the class it is compared with."""

import json
from pathlib import Path

SIZED = [
    ("y-bar-left", "y_bar", "yBarLeft_P", {"side": "left"}),
    ("y-bar-right", "y_bar", "yBarRight_P", {"side": "right"}),
    ("x-bar", "x_bar", "xBar_P", {}),
    ("main-rail", "main_rail", "mainRail_P", {}),
    ("side-wall-left", "side_wall", "sideWallLeft_P", {"side": "left"}),
    ("side-wall-right", "side_wall", "sideWallRight_P", {"side": "right"}),
    ("xy-plate", "xy_plate", "xyPlate_P", {}),
    ("rack-feet", "rack_feet", "rackFeet_P", {"as_printed": True}),
    ("rack-joiner", "rack_joiner", "rackJoiner_P", {}),
    ("stack-connector", "stack_connector", "stackConnectorBottom_P", {}),
    ("hinge-module", "hinge_module", "hingeModule", {}),
    ("magnet-module-left", "magnet_module", "magnetModuleLeft_P", {"side": "left"}),
    ("magnet-module-right", "magnet_module", "magnetModuleRight_P", {"side": "right"}),
]
parts = [
    dict(slug=f"{slug}-{size}", part=f"validation.parts:{fn}", kind="printed", ref=f"stl/{size}/rack/{file}.stl", args={"rack": size, **args})
    for size in ("mini", "micro", "nano")
    for slug, fn, file, args in SIZED
]
out = Path(__file__).resolve().parent.parent / "validation" / "targets.json"
out.write_text(json.dumps({"id": "rackstack", "parts": parts}, indent=1) + "\n")
