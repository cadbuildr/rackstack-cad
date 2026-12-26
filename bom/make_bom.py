"""Write bom.csv for one rack with side walls and feet."""

import csv
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from rackstack.hardware import bought_count, printed_count  # noqa: E402

FIELDS = ["find_number", "part_number", "description", "quantity", "unit", "make", "material", "notes"]
NAMES = {
    "RS-101": "Y bar, left",
    "RS-102": "Y bar, right",
    "RS-103": "X bar",
    "RS-104": "Main rail",
    "RS-105": "Base plate",
    "RS-106": "Side wall, left",
    "RS-107": "Side wall, right",
    "RS-108": "Foot bar",
}
BOUGHT = {
    "M3x16": ("ISO 10642 M3x16", "Countersunk socket screw", "steel", "bars and main rails; stdlib CountersunkSocketScrew"),
    "M3x12": ("ISO 10642 M3x12", "Countersunk socket screw", "steel", "base plates and feet; stdlib CountersunkSocketScrew"),
    "M3 nut": ("ISO 4032 M3", "Hexagon nut", "steel", "measure yours: the slots suit 2.2 mm thick nuts; stdlib ISO4032Nut"),
    "dowel 3x10": ("ISO 8734 3x10", "Dowel pin", "steel", "side wall hinges; stdlib DowelPin"),
    "magnet 6x2": ("", "Disc magnet 6 x 2 mm", "neodymium", "side wall catches, glued into 1.7 mm deep pockets"),
}


def rows():
    out = [
        dict(part_number=n, description=NAMES[n], quantity=q, unit="ea", make="make", material="printed plastic", notes=call)
        for n, call, q in printed_count()
    ]
    for key, q in bought_count().items():
        n, description, material, notes = BOUGHT[key]
        out.append(dict(part_number=n, description=description, quantity=q, unit="ea", make="buy", material=material, notes=notes))
    out.append(dict(part_number="", description="Super glue", quantity=2, unit="ml", make="buy", material="", notes="magnets"))
    return [dict(find_number=i, **r) for i, r in enumerate(out, 1)]


def render():
    f = io.StringIO()
    w = csv.DictWriter(f, FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows())
    return f.getvalue()


if __name__ == "__main__":
    (HERE / "bom.csv").write_text(render())
