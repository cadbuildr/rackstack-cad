"""A frame for 10 inch front panels, 4 units high, without side walls."""

from cadbuildr.foundation import show

from rackstack import RackFrame, ten_inch

show(RackFrame(ten_inch(units=4)))
