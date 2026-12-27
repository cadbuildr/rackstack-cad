"""Write the parts lists, counted from the assembled racks.

``bom.csv`` is the micro rack; the other sizes have a file of their own name."""

import csv
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from rackstack import MICRO, SIZES, RackFrame, ten_inch  # noqa: E402

FIELDS = ["find_number", "part_number", "description", "quantity", "unit", "make", "material", "notes"]
MADE = {
    ("YBar", "left"): ("RS-101", "Y bar, left", 'YBar(rack, "left")'),
    ("YBar", "right"): ("RS-102", "Y bar, right", 'YBar(rack, "right")'),
    ("XBar", None): ("RS-103", "X bar", "XBar(rack)"),
    ("MainRail", None): ("RS-104", "Main rail", "MainRail(rack)"),
    ("XYPlate", None): ("RS-105", "Base plate", "XYPlate(rack)"),
    ("SideWall", "left"): ("RS-106", "Side wall, left", 'SideWall(rack, "left")'),
    ("SideWall", "right"): ("RS-107", "Side wall, right", 'SideWall(rack, "right")'),
    ("RackFeet", None): ("RS-108", "Foot bar", "RackFeet(rack)"),
}
SCREW = "cadbuildr.stdlib CountersunkSocketScrew"
NUT = "cadbuildr.stdlib ISO4032Nut"
BOUGHT = {
    "M3x16": ("DIN 7991 M3x16", "Countersunk socket screw", "steel", f"bars and main rails; {SCREW}"),
    "M3x12": ("DIN 7991 M3x12", "Countersunk socket screw", "steel", f"base plates and feet; {SCREW}"),
    "M3 nut": ("ISO 4032 M3", "Hexagon nut", "steel", f"one for each M3 screw, 2.4 mm thick or less; {NUT}"),
    "M4 nut": (
        "ISO 4032 M4",
        "Hexagon nut",
        "steel",
        f"front panels, two in each unit of the front rails, number chosen here; the screws come with the panel; {NUT}",
    ),
    "dowel 3x10": ("ISO 8734 3x10", "Dowel pin", "steel", "side wall hinges; cadbuildr.stdlib DowelPin"),
    "magnet 6x2": (
        "",
        "Disc magnet 6 x 2 mm",
        "neodymium",
        "side wall catches, glued into 2.05 mm deep pockets; cadbuildr.fabrication Magnet",
    ),
}


def rows(rack=MICRO):
    prints, bought = RackFrame(rack).counts()
    out = []
    for key, (n, description, call) in MADE.items():
        if prints[key]:
            out.append(dict(part_number=n, description=description, quantity=prints.pop(key), unit="ea", make="make",
                            material="printed plastic", notes=call))  # fmt: skip
    for key, (n, description, material, notes) in BOUGHT.items():
        if bought[key]:
            out.append(dict(part_number=n, description=description, quantity=bought.pop(key), unit="ea", make="buy",
                            material=material, notes=notes))  # fmt: skip
    if rack.side_walls:
        out.append(dict(part_number="", description="Super glue", quantity=2, unit="ml", make="buy", material="", notes="magnets"))
    left = +prints + +bought
    if left:
        raise ValueError(f"parts without a row: {left}")
    return [dict(find_number=i, **r) for i, r in enumerate(out, 1)]


def render(rack=MICRO):
    f = io.StringIO()
    w = csv.DictWriter(f, FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows(rack))
    return f.getvalue()


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    for name, rack in {**SIZES, "ten_inch": ten_inch()}.items():
        (out / ("bom.csv" if rack is MICRO else f"{name}.csv")).write_text(render(rack))
