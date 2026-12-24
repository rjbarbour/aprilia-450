"""List where two STEP solids differ. Usage: python compare.py REFERENCE.step OTHER.step"""
import sys

from build123d import Compound, import_step
from nanocct.BRepAlgoAPI import BRepAlgoAPI_Check, BRepAlgoAPI_Cut
from nanocct.NCollection import NCollection_List
from nanocct.TopoDS import TopoDS_Shape


def fuzzy_cut(a, b, tolerance=1e-3):
    """Cut with a tolerance: most faces of the two solids lie on top of each other."""
    args, tools = NCollection_List[TopoDS_Shape](), NCollection_List[TopoDS_Shape]()
    args.Append(a.wrapped)
    tools.Append(b.wrapped)
    op = BRepAlgoAPI_Cut()
    op.SetArguments(args)
    op.SetTools(tools)
    op.SetFuzzyValue(tolerance)
    op.Build()
    return Compound(op.Shape()).solids()


a, b = (import_step(path).solids()[0] for path in sys.argv[1:3])
for path, s in zip(sys.argv[1:3], (a, b)):
    print(f"{path}: {s.volume:.0f} mm3, {len(s.faces())} faces, valid {s.is_valid}, "
          f"passes self-intersection check {BRepAlgoAPI_Check(s.wrapped).IsValid()}")
for name, x, y in (("only in the first", a, b), ("only in the second", b, a)):
    print(name)
    for solid in sorted(fuzzy_cut(x, y), key=lambda s: -s.volume):
        if solid.volume < 20:
            continue
        bb = solid.bounding_box()
        # Where faces coincide the kernel can hand back the shared body as a
        # piece of the difference. It can't be told apart by size alone, so it is
        # listed and marked
        mark = "  <- over half the solid: shared body or a real difference?" \
            if solid.volume > 0.5 * x.volume else ""
        print(f"  {solid.volume:7.0f} mm3  x {bb.min.X:.1f}..{bb.max.X:.1f}  "
              f"y {bb.min.Y:.1f}..{bb.max.Y:.1f}  z {bb.min.Z:.1f}..{bb.max.Z:.1f}{mark}")
