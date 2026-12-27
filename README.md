# Rackstack frame

Parametric Python CAD of the frame of **rackstack**, the modular printable mini
rack for home labs designed in OpenSCAD by
[Zhao Wang (jazwa)](https://github.com/jazwa/rackstack). One rack profile drives
the bars, rails, side walls, plates and feet, as in the original. Every screw,
nut, pin and magnet is in the assembly. Built with CADbuildr Foundation.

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
closed solids, the 10 inch frame assembles without clashes, and they have not
been printed. Neither has stacking sockets, so feet and joiners do not fit them.

## Parts

| Part | Class | Per rack |
|---|---|---|
| Y bar, left | `YBar` | 2 |
| Y bar, right | `YBar(side="right")` | 2 |
| X bar | `XBar` | 4 |
| Main rail | `MainRail` | 4 |
| Side wall, left | `SideWall` | 1 |
| Side wall, right | `SideWall(side="right")` | 1 |
| Base plate | `XYPlate` | 2 |
| Feet | `RackFeet` | 2 |
| Joiner, to stack racks | `RackJoiner` | option |
| Single foot | `StackConnectorBottom` | option |
| Loose hinge seat | `HingeModule` | option |
| Loose magnet seat, left | `MagnetModule(side="left")` | option |
| Loose magnet seat, right | `MagnetModule` | option |

Simpler than the original: the small snap ridges have flat ends. The curves are
true arcs, the original's have 64 sides; only the rounded lower edges of the Y
bars are stepped, in ten rings. The nano base plate leaves out five
1 mm deep pits that the original has where its ventilation slits do not fit.

The nut slots take nuts up to 2.4 mm thick for M3 and 3.2 mm for M4. The magnet
pockets are 2.05 mm deep, for 2 mm thick magnets; the original's are 1.75 mm.

## Joints and fasteners

| Fastener | Holds | Nano, micro, mini | 10 inch |
|---|---|---|---|
| Countersunk screw M3 x 16 | X bars and main rails to Y bars | 16 | 16 |
| Countersunk screw M3 x 12 | base plates and feet to Y bars | 12 | 8 |
| Hexagon nut M3 | one for each screw | 28 | 24 |
| Hexagon nut M4 | front panels, slid into the front rails | | 16 |
| Dowel pin 3 x 10 mm | side wall hinges | 4 | |
| Disc magnet 6 x 2 mm | side walls, shut | 8 | |

The countersinks are drawn for DIN 7991 heads, 6 mm wide for M3. Screws, nuts and
pins come from `cadbuildr-stdlib`, magnets from `cadbuildr-fabrication`.

`RackFrame` connects interfaces, so nothing in it has a typed-in position. Each
screw hole and nut slot carries a `ScrewHole` with its size and grip, each pin
hole a `Bore`, each magnet pocket a `MagnetSeat`. `rackstack/interfaces.py` adds
the joints between two prints: dovetail, rail seat, keyway, stacking plug and
wall hinge. The parts lists in [bom/](bom/) are counted from the assembly, one
file for each size; [bom/bom.csv](bom/bom.csv) is the micro rack.

The lower hinge pins stand in the bars; the upper ones stand in the walls and
reach 1.7 mm into the bars above, as the original's hole depths give.

These holes stay free:

- The M4 holes of the rails hold your equipment. In the 10 inch frame the front
  rails have two nuts for each unit, a number chosen here.
- The sockets in the upper Y bars take the joiners of a second rack: four
  joiners, eight M3 x 12 screws and eight nuts.

## Not included

- Trays, enclosed box, patch panel, angle brackets and the device catalog. The
  original publishes them as OpenSCAD source only.
- The evaluation print (`eval_P`), cut from three of the parts above, and
  `yBar_P.stl`, which no current print file makes.
- The top handle, which has no print file.

## Files

- `rackstack/profile.py`: the rack profile, the clearances and all shared sizes
- `rackstack/interfaces.py`, `rackstack/hardware.py`: the joints and the bought parts
- `rackstack/*.py`: one module per part; `_geom.py` holds the shared helpers
- `views/`: the 3D views of the project page
- `site/`: the project page
- `scripts/export_step.py`: STL and STEP files of one size. STEP is a trial: the
  main rail and Y bars have gaps, and most curves are facets
- `tests/`: every part builds as one closed solid of the original's size,
  every screw holds a nut, nothing clashes, and the parts lists match the assembly

## Credits and licence

rackstack is designed by Zhao Wang (jazwa) and its contributors, MIT. The
dimensions are read from the source of commit
`8e296e935aad89a6d1a5023da79becc634c10c2d`; no CAD file of it is bundled. This
remake is MIT too: see [LICENSE](LICENSE) and [NOTICE](NOTICE).
