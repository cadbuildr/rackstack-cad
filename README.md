# Rackstack frame

Parametric Python CAD of the frame of **rackstack**, the modular printable mini
rack for home labs designed in OpenSCAD by
[Zhao Wang (jazwa)](https://github.com/jazwa/rackstack). One rack profile drives
the bars, rails, side walls, plates and feet, as in the original. Built with
CADbuildr Foundation.

This is an independent remake. It is not made or endorsed by the author of
rackstack.

![The micro rack](preview.png)

[Project page](https://cadbuildr--rackstack.cadbuildr.io/) ·
[Turn it around in 3D](https://hub.cadbuildr.com/projects/cadbuildr/rackstack) ·
[Original project](https://github.com/jazwa/rackstack)

## Install

You need [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/cadbuildr/rackstack-cad && cd rackstack-cad
uv sync
uv run pytest
```

## Use

```python
from cadbuildr.foundation import show
from rackstack import MINI, Fits, MainRail, Rack, RackFrame, SideWall, YBar, ten_inch

show(RackFrame(MINI))                              # the assembled rack
show(RackFrame(MINI, walls=(110, 0)))              # with its left wall open

show(YBar(MINI))                                   # also MICRO and NANO
show(YBar(MINI, side="right"))

mine = Rack(width=190, depth=150, holes=20, fits=Fits(xy=0.3))
show(SideWall(mine))                               # every other part takes it too

show(MainRail(ten_inch(units=4)))                  # EIA-310 holes, 236.525 mm apart
show(YBar(Rack(180, 180, 12, side_walls=False)))   # 20 mm narrower frame
```

`width` and `depth` are the largest device the rack takes, `holes` the number of
mounting holes on a rail. `Fits` holds the print clearances of the original's
`config/print.scad` under their own names: change them there and every socket
follows. Units are millimetres.

The 10 inch rack and the frame without side walls are additions. They build as
closed solids, the 10 inch frame assembles without clashes, and they have not been printed. Neither has stacking sockets, so feet
and joiners do not fit them.

## Parts

| Part | Class | Per rack | IoU mini / micro / nano |
|---|---|---|---|
| Y bar, left | `YBar` | 2 | 0.9983 / 0.9984 / 0.9985 |
| Y bar, right | `YBar(side="right")` | 2 | 0.9985 / 0.9984 / 0.9987 |
| X bar | `XBar` | 4 | 0.9999 / 0.9999 / 0.9999 |
| Main rail | `MainRail` | 4 | 0.9996 / 0.9997 / 0.9997 |
| Side wall, left | `SideWall` | 1 | 0.9991 / 0.9980 / 0.9991 |
| Side wall, right | `SideWall(side="right")` | 1 | 0.9988 / 0.9988 / 0.9987 |
| Base plate | `XYPlate` | 2 | 1.0000 / 1.0000 / 0.9958 |
| Feet | `RackFeet` | 2 | 0.9997 / 0.9997 / 0.9996 |
| Joiner, to stack racks | `RackJoiner` | option | 0.9993 / 0.9993 / 0.9993 |
| Single foot | `StackConnectorBottom` | option | 0.9995 / 0.9995 / 0.9995 |
| Loose hinge seat | `HingeModule` | option | 1.0000 / 1.0000 / 1.0000 |
| Loose magnet seat, left | `MagnetModule(side="left")` | option | 1.0000 / 1.0000 / 1.0000 |
| Loose magnet seat, right | `MagnetModule` | option | 1.0000 / 1.0000 / 1.0000 |

IoU is the shared volume of two shapes divided by their combined volume; 1 is a
perfect match. All 39 scores compare with the published STL files of the three
sizes; `validation/targets.json` lists what is compared with what.

Simpler than the original: the small snap ridges have flat ends. The curves are
true arcs, the original's have 64 sides; only the rounded lower edges of the Y
bars are stepped, in ten rings. The nano base plate leaves out five
1 mm deep pits that the original has where its ventilation slits do not fit.

Every joint has a named anchor on both parts (`x_bar_front` and `near`,
`rail_front` and `bottom`, `plate_front`, `stack_front`, `dowel`, `magnet`).
[bom/bom.csv](bom/bom.csv) lists one rack: screws, nuts and dowel pins come from
`cadbuildr-stdlib`. The screws, nuts, pins and magnets are not in the
assembly.

## Not remade

- Trays, enclosed box, patch panel, angle brackets and the device catalog. The
  original publishes them as OpenSCAD source only, with no mesh to compare with.
- The evaluation print (`eval_P`), cut from three of the parts above, and
  `yBar_P.stl`, which no current print file makes.
- The top handle, which has no print file.

## Files

- `rackstack/profile.py`: the rack profile, the clearances and all shared sizes
- `rackstack/*.py`: one module per part; `_geom.py` holds the shared helpers
- `views/`: the 3D views of the project page
- `site/`: the project page
- `scripts/export_step.py`: STL and STEP files of one size. STEP is a trial: the
  main rail and Y bars have gaps, and most curves are facets
- `tests/`: every part builds as one closed solid of the original's size

## Credits and licence

rackstack is designed by Zhao Wang (jazwa) and its contributors, MIT. The
dimensions are read from the source of commit
`8e296e935aad89a6d1a5023da79becc634c10c2d`; no CAD file of it is bundled. This
remake is MIT too: see [LICENSE](LICENSE) and [NOTICE](NOTICE).
