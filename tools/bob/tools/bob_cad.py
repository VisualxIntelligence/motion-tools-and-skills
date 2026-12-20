"""Inspect closed solid bodies in a local STEP file using optional OpenCascade bindings."""
from __future__ import annotations

import argparse
from collections import Counter
import io
import json
import math
from pathlib import Path

MAX_BYTES = 32 * 1024 * 1024


def explore(shape, kind):
    from OCP.TopExp import TopExp_Explorer

    cursor = TopExp_Explorer(shape, kind)
    while cursor.More():
        yield cursor.Current()
        cursor.Next()


def surface(face):
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.TopAbs import TopAbs_REVERSED

    adaptor = BRepAdaptor_Surface(face)
    kind = adaptor.GetType().name.removeprefix("GeomAbs_")
    data = {"type": kind}
    if kind in ("Plane", "Cylinder", "Cone", "Sphere", "Torus"):
        value = getattr(adaptor, kind)()
        frame = value.Position()
        data.update(origin=frame.Location().Coord(), axis=frame.Direction().Coord())
        if kind in ("Cylinder", "Sphere"):
            data["diameter"] = 2 * value.Radius()
        if kind == "Cylinder":
            data["internal"] = face.Orientation() == TopAbs_REVERSED
            data["length"] = adaptor.LastVParameter() - adaptor.FirstVParameter()
            data["angle"] = adaptor.LastUParameter() - adaptor.FirstUParameter()
        if kind == "Cone":
            data.update(half_angle=value.SemiAngle(), reference_radius=value.RefRadius())
        if kind == "Torus":
            data.update(major_radius=value.MajorRadius(), minor_radius=value.MinorRadius())
    elif kind in ("BSplineSurface", "BezierSurface"):
        data.update(degree=[adaptor.UDegree(), adaptor.VDegree()],
                    poles=[adaptor.NbUPoles(), adaptor.NbVPoles()],
                    rational=adaptor.IsURational() or adaptor.IsVRational())
    return data


def read_step(data: bytes):
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDocStd import TDocStd_Document
    from OCP.XCAFDoc import XCAFDoc_DocumentTool

    if len(data) > MAX_BYTES or not data.lstrip().startswith(b"ISO-10303-21;"):
        raise ValueError("Expected a STEP file up to 32 MiB")
    doc = TDocStd_Document(TCollection_ExtendedString("BinXCAF"))
    # OpenCascade transfers into the target document's length unit.
    XCAFDoc_DocumentTool.SetLengthUnit_s(doc, 0.001)  # one mm in metres
    reader = STEPCAFControl_Reader()
    if reader.ReadStream("part.step", io.BytesIO(data)) != IFSelect_RetDone:
        raise ValueError("STEP parse failed")
    model = reader.Reader().StepModel()
    if model.NbEntities() > 1_000_000:
        raise ValueError("STEP entity budget exceeded")
    kinds = Counter(model.Entity(i).DynamicType().Name().split("_", 1)[-1]
                    for i in range(1, model.NbEntities() + 1))
    if any("Document" in name or "External" in name for name in kinds):
        raise ValueError("Use a self-contained STEP file without external document references")
    if not reader.Transfer(doc):
        raise ValueError("No STEP roots could be transferred")
    return doc, kinds


def inspect(doc, point=None):
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
    from OCP.BRepCheck import BRepCheck_Analyzer
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    from OCP.TDataStd import TDataStd_Name
    from OCP.TDF import TDF_Label
    from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS
    from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool as Shapes
    from OCP.collections import Sequence_TDF_Label
    from OCP.gp import gp_Pnt

    if point is not None:
        if len(point) != 3 or not all(math.isfinite(x) for x in point):
            raise ValueError("Expected three finite coordinates in mm")
        vertex = BRepBuilderAPI_MakeVertex(gp_Pnt(*point)).Vertex()
    roots = Sequence_TDF_Label()
    XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()).GetFreeShapes(roots)
    pending = [(roots.Value(i), TopLoc_Location(), []) for i in range(roots.Length(), 0, -1)]
    solids = []
    nearest = None
    visits = faces = 0
    while pending:
        label, location, path = pending.pop()
        visits += 1
        if visits > 16384 or len(path) > 64:
            raise ValueError("Excessive assembly depth or occurrence count")
        if Shapes.IsReference_s(label):
            location = location.Multiplied(Shapes.GetLocation_s(label))
            target = TDF_Label()
            if not Shapes.GetReferredShape_s(label, target):
                raise ValueError("Broken assembly reference")
            label = target
        name = TDataStd_Name()
        title = name.Get().ToExtString() if label.FindAttribute(name.GetID_s(), name) else "unnamed"
        path = [*path, title]
        children = Sequence_TDF_Label()
        if Shapes.GetComponents_s(label, children):
            pending.extend((children.Value(i), location, path) for i in range(children.Length(), 0, -1))
            continue
        shape = Shapes.GetShape_s(label).Moved(location)
        if not BRepCheck_Analyzer(shape).IsValid():
            raise ValueError(f"Invalid STEP topology in {title}")
        accounted = 0
        for solid in explore(shape, TopAbs_SOLID):
            if len(solids) >= 4096:
                raise ValueError("Too many solid occurrences")
            props = GProp_GProps()
            BRepGProp.VolumeProperties_s(solid, props, 1e-8)
            descriptions = []
            for item in explore(solid, TopAbs_FACE):
                faces += 1
                accounted += 1
                if faces > 200000:
                    raise ValueError("Too many faces")
                face = TopoDS.Face(item)
                tag = surface(face)
                if point is not None:
                    query = BRepExtrema_DistShapeShape(vertex, face)
                    if not query.IsDone() or not query.NbSolution():
                        raise ValueError("Surface distance calculation failed")
                    if nearest is None or query.Value() < nearest["distance"]:
                        nearest = dict(solid=len(solids), face=len(descriptions), surface=tag,
                                       distance=query.Value(), position=query.PointOnShape2(1).Coord())
                descriptions.append(tag)
            solids.append(dict(path=path, volume=props.Mass(), center=props.CentreOfMass().Coord(),
                               surfaces=descriptions))
        if not accounted or accounted != sum(1 for _ in explore(shape, TopAbs_FACE)):
            raise ValueError(f"Expected closed solid bodies only in {title}")
    if not solids:
        raise ValueError("STEP contains no solids")
    report = {"unit": "mm", "solids": solids}
    if nearest is not None:
        report["probe"] = nearest
    return report


def inspect_step(data: bytes, *, point=None):
    """Return bodies, STEP entity counts, and optionally nearest-face distance."""
    doc, kinds = read_step(data)
    report = inspect(doc, point)
    report["entities"] = kinds
    return report


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("--point", type=float, nargs=3, metavar=("X", "Y", "Z"),
                     help="Report the nearest trimmed face to a point in millimetres")
    args = cli.parse_args()
    try:
        with args.input.open("rb") as stream:
            report = inspect_step(stream.read(MAX_BYTES + 1), point=args.point)
        print(json.dumps(report, allow_nan=False))
    except ImportError:
        cli.exit(1, 'STEP inspection requires: python -m pip install "cadquery-ocp>=8,<9"\n')
    except (OSError, ValueError, RuntimeError) as exc:
        cli.exit(1, f"STEP inspection failed: {exc}\n")


if __name__ == "__main__":
    main()
