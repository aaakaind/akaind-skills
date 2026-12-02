#!/usr/bin/env python3
"""Check a BIM twin OpenUSD export and optionally convert it to binary .usdc.

Usage:
    python3 check_usd.py building.usda            # check, exit 1 on failures
    python3 check_usd.py building.usda --to-usdc  # check, then write building.usdc

Needs usd-core:  pip install usd-core  (add --break-system-packages in the workspace)

Checks:
  - stage opens, metersPerUnit == 1, upAxis set, defaultPrim set
  - every Mesh has a uniform int[] primvars:eid with one value per face
  - every eid used by a mesh exists in /<root>/Elements as E_<eid>
  - every element prim has ifc:class and a SemanticsLabelsAPI:ifc label
"""
import argparse
import sys
from pathlib import Path

try:
    from pxr import Sdf, Usd, UsdGeom, UsdSemantics
except ImportError:
    sys.exit("usd-core is not installed: pip install usd-core")


def check(path):
    fails, warns = [], []
    stage = Usd.Stage.Open(str(path))
    if stage is None:
        return [f"could not open {path}"], warns, {}

    mpu = UsdGeom.GetStageMetersPerUnit(stage)
    if abs(mpu - 1.0) > 1e-9:
        fails.append(f"metersPerUnit is {mpu}, expected 1")
    if not stage.HasAuthoredMetadata("upAxis"):
        fails.append("upAxis not authored")
    root = stage.GetDefaultPrim()
    if not root:
        fails.append("defaultPrim not set")
        return fails, warns, {}

    elements = {}
    cat = stage.GetPrimAtPath(root.GetPath().AppendChild("Elements"))
    if cat:
        for p in cat.GetChildren():
            name = p.GetName()
            if not name.startswith("E_"):
                continue
            try:
                eid = int(name[2:])
            except ValueError:
                warns.append(f"element prim with non-numeric id: {p.GetPath()}")
                continue
            elements[eid] = p
            if not p.GetAttribute("ifc:class"):
                fails.append(f"{p.GetPath()} has no ifc:class")
            labels = UsdSemantics.LabelsAPI(p, "ifc")
            if not p.HasAPI(UsdSemantics.LabelsAPI, "ifc") or not labels.GetLabelsAttr().Get():
                fails.append(f"{p.GetPath()} has no semantics:labels:ifc")
    else:
        fails.append(f"no element catalog at {root.GetPath()}/Elements")

    meshes, faces, used = 0, 0, set()
    for p in stage.Traverse():
        if not p.IsA(UsdGeom.Mesh):
            continue
        meshes += 1
        mesh = UsdGeom.Mesh(p)
        counts = mesh.GetFaceVertexCountsAttr().Get() or []
        faces += len(counts)
        pv = UsdGeom.PrimvarsAPI(p).GetPrimvar("eid")
        if not pv:
            fails.append(f"{p.GetPath()} has no primvars:eid")
            continue
        if pv.GetInterpolation() != UsdGeom.Tokens.uniform:
            fails.append(f"{p.GetPath()} eid interpolation is {pv.GetInterpolation()}, expected uniform")
        vals = pv.Get() or []
        if len(vals) != len(counts):
            fails.append(f"{p.GetPath()} has {len(vals)} eids for {len(counts)} faces")
        used.update(int(v) for v in vals)

    missing = sorted(used - set(elements))
    if missing:
        fails.append(f"{len(missing)} eids used by meshes but missing from the catalog, e.g. {missing[:5]}")
    unused = len(set(elements) - used)
    if unused:
        warns.append(f"{unused} catalog elements have no faces (fine for hidden or non-geometric elements)")

    stats = {"meshes": meshes, "faces": faces, "elements": len(elements), "metersPerUnit": mpu,
             "upAxis": UsdGeom.GetStageUpAxis(stage), "defaultPrim": str(root.GetPath())}
    return fails, warns, stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("usd")
    ap.add_argument("--to-usdc", action="store_true", help="write a binary .usdc next to the input")
    a = ap.parse_args()
    src = Path(a.usd)
    fails, warns, stats = check(src)
    for k, v in stats.items():
        print(f"{k}: {v}")
    for w in warns:
        print(f"WARN  {w}")
    for f in fails:
        print(f"FAIL  {f}")
    if fails:
        sys.exit(1)
    print("PASS")
    if a.to_usdc:
        out = src.with_suffix(".usdc")
        Sdf.Layer.FindOrOpen(str(src)).Export(str(out))
        print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
