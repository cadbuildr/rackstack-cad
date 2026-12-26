"""Size, volume and closedness of every published mesh. Writes out/original.json."""
import hashlib, json, os
from pathlib import Path

import trimesh

root = Path(os.environ["CR"]) / "rackstack"
rows = []
for p in sorted((root / "stl").rglob("*.stl")):
    m = trimesh.load(p, force="mesh")
    m.merge_vertices()
    rows.append(dict(file=str(p.relative_to(root)), md5=hashlib.md5(p.read_bytes()).hexdigest()[:8],
                     size=[round(float(v), 2) for v in m.extents], volume=round(abs(float(m.volume)), 1),
                     closed=bool(m.is_watertight), bodies=len(m.split(only_watertight=False))))
    print(rows[-1], flush=True)
Path("out").mkdir(exist_ok=True)
Path("out/original.json").write_text(json.dumps(rows, indent=1))
