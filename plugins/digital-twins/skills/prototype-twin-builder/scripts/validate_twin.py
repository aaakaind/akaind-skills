#!/usr/bin/env python3
"""Validate a prototype twin before anyone trusts it.

Usage:
    python3 validate_twin.py twin.json [twin.usda] [--materials materials.json]

Checks twin.json (structure, ids, provenance, requirement-to-test coverage) and, if given, the
exported USD (units, physics scene, rigid bodies with mass and colliders, joint targets, limits,
joint frames that agree in world space, semantic labels). Prints the assumption register: every
input still marked "assumed", which is the shopping list of cheap physical measurements.

Exit 1 on any FAIL. This is a quick subset in the spirit of NVIDIA's SimReady Foundation
capabilities (Units, Rigid Bodies and Colliders, Joints, Physics Materials, Semantic Labels);
run the official Omniverse Asset Validator on the workstation for the full check.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRCS = {"measured", "datasheet", "handbook", "code", "computed", "assumed"}
BODIES = {"fixed", "dynamic", "kinematic"}
JOINTS = {"revolute", "prismatic", "fixed"}
RUNGS = {f"L{i}" for i in range(7)}
CMPS = {"<=", ">=", "<", ">", "=="}


def check_json(twin, mats):
    F, W, assumed = [], [], []
    for k in ("name", "parts", "requirements", "tests"):
        if k not in twin:
            F.append(f"missing top-level '{k}'")
    if twin.get("units", "SI") != "SI":
        F.append("units must be SI (m, kg, s, N, Pa, K)")
    if twin.get("upAxis", "Z") != "Z":
        F.append("upAxis must be Z (matches the USD export and Rapier gravity set-up)")

    lib = {k: v for k, v in mats.items() if isinstance(v, dict) and "density" in v}
    lib.update(twin.get("materials", {}))
    parts = {p.get("id"): p for p in twin.get("parts", [])}
    if len(parts) != len(twin.get("parts", [])):
        F.append("duplicate or missing part ids")
    used_mats = set()
    for pid, p in parts.items():
        m = p.get("material")
        if m not in lib:
            F.append(f"part {pid}: unknown material {m}")
        else:
            used_mats.add(m)
        if p.get("body", "dynamic") not in BODIES:
            F.append(f"part {pid}: body must be one of {sorted(BODIES)}")
        if "geom" not in p or "type" not in p["geom"]:
            F.append(f"part {pid}: geom.type missing")
        ms = p.get("mass") or {}
        if ms.get("value") is not None:
            if ms.get("src") not in SRCS:
                F.append(f"part {pid}: mass needs src in {sorted(SRCS)}")
            elif ms["src"] == "assumed":
                assumed.append(f"part {pid} mass {ms['value']} kg")
    for m in sorted(used_mats):
        src = lib[m].get("src")
        if src not in SRCS:
            F.append(f"material {m}: src missing or invalid")
        elif src == "assumed":
            assumed.append(f"material {m} ({lib[m].get('name', m)}) properties")
        for key in ("density", "E", "yield"):
            if not (isinstance(lib[m].get(key), (int, float)) and lib[m][key] > 0):
                F.append(f"material {m}: {key} must be > 0")
    if not any(p.get("body") == "fixed" for p in parts.values()) and not any(j.get("parent") is None for j in twin.get("joints", [])):
        W.append("nothing is fixed or jointed to the world: under gravity the whole assembly falls")

    jids = set()
    for j in twin.get("joints", []):
        jid = j.get("id")
        if jid in jids:
            F.append(f"duplicate joint id {jid}")
        jids.add(jid)
        if j.get("type") not in JOINTS:
            F.append(f"joint {jid}: type must be one of {sorted(JOINTS)}")
        if j.get("parent") is not None and j["parent"] not in parts:
            F.append(f"joint {jid}: unknown parent {j['parent']}")
        if j.get("child") not in parts:
            F.append(f"joint {jid}: unknown child {j.get('child')}")
        elif parts[j["child"]].get("body") == "fixed":
            F.append(f"joint {jid}: child {j['child']} is fixed, so the joint can never move")
        if j.get("type") != "fixed":
            ax = j.get("axis", [0, 0, 0])
            if sum(a * a for a in ax) < 1e-12:
                F.append(f"joint {jid}: axis is zero")
        lim = j.get("limits")
        if lim and not lim[0] < lim[1]:
            F.append(f"joint {jid}: limits must be [lower, upper] with lower < upper")
        if "anchor" not in j:
            F.append(f"joint {jid}: anchor (world point) missing")
        if j.get("drive") and j["drive"].get("src") == "assumed":
            assumed.append(f"joint {jid} drive stiffness/damping")

    for l in twin.get("loads", []):
        if l.get("part") not in parts:
            F.append(f"load {l.get('id')}: unknown part {l.get('part')}")
        if l.get("src") not in SRCS:
            F.append(f"load {l.get('id')}: src missing or invalid")
        elif l["src"] == "assumed":
            assumed.append(f"load {l.get('id')}: {l.get('note', l.get('F'))}")

    reqs = {r.get("id"): r for r in twin.get("requirements", [])}
    for rid, r in reqs.items():
        for k in ("text", "metric", "limit", "cmp"):
            if k not in r:
                F.append(f"requirement {rid}: missing {k}")
        if r.get("cmp") not in CMPS:
            F.append(f"requirement {rid}: cmp must be one of {sorted(CMPS)}")
    covered = set()
    for t in twin.get("tests", []):
        tid = t.get("id")
        if t.get("req") not in reqs:
            F.append(f"test {tid}: unknown requirement {t.get('req')}")
        covered.add(t.get("req"))
        if t.get("rung") not in RUNGS:
            F.append(f"test {tid}: rung must be L0..L6")
        if not t.get("method"):
            F.append(f"test {tid}: method missing")
        if t.get("result") is not None and t.get("verdict") not in {"PASS", "MARGINAL", "FAIL", "NOT RUN"}:
            F.append(f"test {tid}: result without a verdict")
    for rid in reqs:
        if rid not in covered:
            F.append(f"requirement {rid} has no test")
    for name, spec in (twin.get("variants") or {}).items():
        if spec.get("default") not in spec.get("options", {}):
            F.append(f"variant {name}: default is not one of its options")
    return F, W, assumed


def check_usd(path):
    from pxr import Gf, Usd, UsdGeom, UsdPhysics, UsdSemantics
    F, W = [], []
    stage = Usd.Stage.Open(str(path))
    if not stage:
        return [f"cannot open {path}"], W
    if abs(UsdGeom.GetStageMetersPerUnit(stage) - 1) > 1e-9:
        F.append("metersPerUnit != 1")
    if abs(UsdPhysics.GetStageKilogramsPerUnit(stage) - 1) > 1e-9:
        F.append("kilogramsPerUnit != 1")
    if UsdGeom.GetStageUpAxis(stage) != UsdGeom.Tokens.z:
        F.append("upAxis != Z")
    if not stage.GetDefaultPrim():
        F.append("defaultPrim not set")
    if not any(p.IsA(UsdPhysics.Scene) for p in stage.Traverse()):
        F.append("no PhysicsScene")

    def world(prim):
        return UsdGeom.Xformable(prim).ComputeLocalToWorldTransform(Usd.TimeCode.Default())

    bodies = 0
    for p in stage.Traverse():
        if p.HasAPI(UsdPhysics.RigidBodyAPI):
            bodies += 1
            m = UsdPhysics.MassAPI(p)
            mass = m.GetMassAttr().Get() if p.HasAPI(UsdPhysics.MassAPI) else None
            if not mass or mass <= 0:
                F.append(f"{p.GetPath()}: rigid body without positive MassAPI mass")
            if not any(c.HasAPI(UsdPhysics.CollisionAPI) for c in Usd.PrimRange(p)):
                F.append(f"{p.GetPath()}: rigid body without a collider")
        if p.HasAPI(UsdPhysics.CollisionAPI) and p.IsA(UsdGeom.Mesh) and not p.HasAPI(UsdPhysics.MeshCollisionAPI):
            F.append(f"{p.GetPath()}: mesh collider without an approximation")
        if p.GetAttribute("twin:partId") and not (p.HasAPI(UsdSemantics.LabelsAPI, "class")):
            F.append(f"{p.GetPath()}: part without semantics:labels:class")
        if p.IsA(UsdPhysics.Joint):
            j = UsdPhysics.Joint(p)
            frames = []
            for k, rel, pos, rot in ((0, j.GetBody0Rel(), j.GetLocalPos0Attr(), j.GetLocalRot0Attr()),
                                     (1, j.GetBody1Rel(), j.GetLocalPos1Attr(), j.GetLocalRot1Attr())):
                t = rel.GetTargets()
                if t and not stage.GetPrimAtPath(t[0]):
                    F.append(f"{p.GetPath()}: body{k} target {t[0]} does not exist")
                    continue
                M = world(stage.GetPrimAtPath(t[0])) if t else Gf.Matrix4d(1)
                lp, lr = Gf.Vec3d(pos.Get() or Gf.Vec3f(0)), Gf.Rotation(Gf.Quatd(rot.Get() or Gf.Quatf(1)))
                frames.append((M.Transform(lp), (lr * Gf.Rotation(M.ExtractRotationQuat())).TransformDir(Gf.Vec3d(1, 0, 0))))
            if not j.GetBody1Rel().GetTargets():
                F.append(f"{p.GetPath()}: body1 not set")
            if len(frames) == 2:
                if (frames[0][0] - frames[1][0]).GetLength() > 1e-5:
                    F.append(f"{p.GetPath()}: joint frames disagree in world position by {(frames[0][0] - frames[1][0]).GetLength():.2e} m")
                if (frames[0][1] - frames[1][1]).GetLength() > 1e-5:
                    F.append(f"{p.GetPath()}: joint axes disagree in world orientation")
            for cls in (UsdPhysics.RevoluteJoint, UsdPhysics.PrismaticJoint):
                if p.IsA(cls):
                    lo, hi = cls(p).GetLowerLimitAttr().Get(), cls(p).GetUpperLimitAttr().Get()
                    if lo is not None and hi is not None and not lo < hi:
                        F.append(f"{p.GetPath()}: lowerLimit {lo} >= upperLimit {hi}")
    if bodies == 0:
        W.append("no rigid bodies: fine for a static fit check, not for dynamics")
    return F, W


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("twin")
    ap.add_argument("usd", nargs="?")
    ap.add_argument("--materials", default=str(HERE.parent / "assets" / "materials.json"))
    a = ap.parse_args()
    twin = json.loads(Path(a.twin).read_text())
    mats = json.loads(Path(a.materials).read_text())
    F, W, assumed = check_json(twin, mats)
    if a.usd:
        f2, w2 = check_usd(a.usd)
        F += f2
        W += w2
    for w in W:
        print(f"WARN  {w}")
    for f in F:
        print(f"FAIL  {f}")
    print(f"\nAssumption register ({len(assumed)}): measure these to firm up MARGINAL verdicts")
    for s in assumed:
        print(f"  - {s}")
    print("\nFAIL" if F else "\nPASS")
    sys.exit(1 if F else 0)


if __name__ == "__main__":
    main()
