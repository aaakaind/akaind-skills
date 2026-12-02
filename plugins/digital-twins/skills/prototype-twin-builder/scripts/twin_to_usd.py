#!/usr/bin/env python3
"""twin.json -> OpenUSD stage with physics, ready for usdview, Omniverse, Isaac Sim or Newton.

Usage:
    python3 twin_to_usd.py twin.json -o twin.usda [--materials materials.json]
                           [--variant arm_section=B ...] [--report mass.json] [--usdc]

Needs usd-core and numpy:  pip install usd-core numpy  (add --break-system-packages in the workspace)

What it writes (Z-up, metres, kilograms, seconds):
  /<Root>                     Xform, defaultPrim; ArticulationRootAPI if twin.articulation is true
  /<Root>/PhysicsScene        gravity -Z, 9.81 m/s2
  /<Root>/Parts/<id>          Xform per part; RigidBodyAPI + MassAPI unless body == "fixed"
  /<Root>/Parts/<id>/geom     Cube | Cylinder | Sphere | Mesh with CollisionAPI, visual + physics material
  /<Root>/Joints/<id>         Revolute | Prismatic | Fixed joints, X-aligned frames, limits, DriveAPI
  /<Root>/Looks, /PhysicsMaterials
  semantics:labels:class on every part; twin:* custom attributes carry ids and provenance.

Mass properties come from geometry x density (analytic for primitives, divergence theorem for STL
meshes). A part with a measured mass keeps the computed shape distribution, scaled to that mass.
"""
import argparse
import copy
import json
import math
import struct
import sys
from pathlib import Path

try:
    import numpy as np
    from pxr import Gf, Sdf, Usd, UsdGeom, UsdPhysics, UsdSemantics, UsdShade, Vt
except ImportError as e:
    sys.exit(f"missing dependency ({e}). pip install usd-core numpy")

HERE = Path(__file__).resolve().parent
AXES = {"X": 0, "Y": 1, "Z": 2}


# ---------- variants ----------
def apply_variants(twin, selections):
    """Patch twin with chosen variant options. Option patches use dotted paths whose list
    segments are matched by id, e.g. "parts.arm.geom.b": 0.03."""
    twin = copy.deepcopy(twin)
    chosen = {}
    for name, spec in (twin.get("variants") or {}).items():
        opt = selections.get(name, spec.get("default"))
        if opt not in spec["options"]:
            sys.exit(f"variant {name}: unknown option {opt}")
        chosen[name] = opt
        for path, value in spec["options"][opt].get("set", {}).items():
            node, keys = twin, path.split(".")
            for k in keys[:-1]:
                node = next(x for x in node if x.get("id") == k) if isinstance(node, list) else node[k]
            node[keys[-1]] = value
    twin["_variants"] = chosen
    return twin


# ---------- geometry and mass properties ----------
def axis_inertia(i_axis, i_perp, axis):
    d = [i_perp, i_perp, i_perp]
    d[AXES[axis]] = i_axis
    return np.diag(d)


def box_props(sx, sy, sz):
    v = sx * sy * sz
    return v, np.diag([(sy**2 + sz**2), (sx**2 + sz**2), (sx**2 + sy**2)]) * v / 12


def read_stl(path, scale):
    data = Path(path).read_bytes()
    tris = []
    if data[:5] == b"solid" and b"facet" in data[:400]:
        verts = [tuple(float(t) for t in ln.split()[1:4]) for ln in data.decode(errors="ignore").splitlines()
                 if ln.strip().startswith("vertex")]
        tris = [verts[i:i + 3] for i in range(0, len(verts), 3)]
    else:
        n = struct.unpack_from("<I", data, 80)[0]
        for k in range(n):
            vals = struct.unpack_from("<12f", data, 84 + 50 * k)
            tris.append([vals[3:6], vals[6:9], vals[9:12]])
    return np.array(tris, dtype=float) * scale


def mesh_props(tris):
    """Volume, centroid and inertia (unit density, about centroid) of a closed triangle mesh."""
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    v6 = np.einsum("ij,ij->i", a, np.cross(b, c))
    vol = v6.sum() / 6
    if vol <= 0:
        raise ValueError("mesh volume is not positive: check it is closed and outward-facing")
    s = a + b + c
    cen = (v6[:, None] * s).sum(0) / 24 / vol
    C = np.zeros((3, 3))
    for p in (a, b, c, s):
        C += np.einsum("i,ij,ik->jk", v6 / 120, p, p)
    C -= vol * np.outer(cen, cen)
    return vol, cen, np.trace(C) * np.eye(3) - C


def box_mesh(lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    q = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return p, q


def section_axes(axis):
    """Which global axes carry the section width b and height h for a prism along `axis`.
    h runs along global Z (the gravity direction) unless the prism itself is vertical."""
    a = AXES[axis]
    if a == 2:
        return 0, 1
    return (1 if a == 0 else 0), 2


def tube_mesh(outer, inner, length, axis, rect, seg=32):
    """Hollow prism along `axis`: rect -> outer/inner are (b, h); round -> radii.
    Faces are wound so normals point out of the material (positive signed volume)."""
    a = AXES[axis]
    u, w = section_axes(axis)
    if rect:
        (bo, ho), (bi, hi) = outer, inner
        ring = lambda b, h: [(-b / 2, -h / 2), (b / 2, -h / 2), (b / 2, h / 2), (-b / 2, h / 2)]
        ro, ri = ring(bo, ho), ring(bi, hi)
    else:
        ro = [(outer * math.cos(2 * math.pi * k / seg), outer * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
        ri = [(inner * math.cos(2 * math.pi * k / seg), inner * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
    n = len(ro)
    pts = []
    for end in (-length / 2, length / 2):
        for r in (ro, ri):
            for (x, y) in r:
                v = [0.0, 0.0, 0.0]
                v[u], v[w], v[a] = x, y, end
                pts.append(tuple(v))
    O0, I0, O1, I1 = 0, n, 2 * n, 3 * n
    faces = []
    for k in range(n):
        j = (k + 1) % n
        faces += [(O0 + k, O0 + j, O1 + j, O1 + k), (I0 + j, I0 + k, I1 + k, I1 + j),
                  (O0 + j, O0 + k, I0 + k, I0 + j), (O1 + k, O1 + j, I1 + j, I1 + k)]
    P = np.array(pts)
    vol = sum(np.dot(P[f[0]], np.cross(P[f[i]], P[f[i + 1]])) for f in faces for i in range(1, len(f) - 1))
    if vol < 0:
        faces = [tuple(reversed(f)) for f in faces]
    return pts, faces


def geom_props(g, base_dir):
    """Return (volume, centroid in part frame, unit-density inertia about centroid, usd spec)."""
    t, off = g["type"], np.array(g.get("offset", [0, 0, 0]), float)
    if t == "box":
        v, I = box_props(*g["size"])
        return v, off, I, {"kind": "Cube", "size": g["size"]}
    if t == "cylinder":
        r, h, ax = g["radius"], g["height"], g.get("axis", "Z")
        v = math.pi * r * r * h
        return v, off, axis_inertia(v * r * r / 2, v * (3 * r * r + h * h) / 12, ax), {"kind": "Cylinder", "radius": r, "height": h, "axis": ax}
    if t == "sphere":
        r = g["radius"]
        v = 4 / 3 * math.pi * r**3
        return v, off, np.eye(3) * 0.4 * v * r * r, {"kind": "Sphere", "radius": r}
    if t == "tube":
        R, wall, L, ax = g["D"] / 2, g["t"], g["length"], g.get("axis", "Z")
        r = R - wall
        v = math.pi * (R * R - r * r) * L
        I = axis_inertia(v * (R * R + r * r) / 2, v * (3 * (R * R + r * r) + L * L) / 12, ax)
        pts, faces = tube_mesh(R, r, L, ax, rect=False)
        return v, off, I, {"kind": "Mesh", "points": pts, "faces": faces, "approx": "convexDecomposition"}
    if t == "rectTube":
        b, h, wall, L, ax = g["b"], g["h"], g["t"], g["length"], g.get("axis", "Z")
        a = AXES[ax]
        u, w = section_axes(ax)
        so, si = [0.0] * 3, [0.0] * 3
        so[u], so[w], so[a] = b, h, L
        si[u], si[w], si[a] = b - 2 * wall, h - 2 * wall, L
        vo, Io = box_props(*so)
        vi, Ii = box_props(*si)
        pts, faces = tube_mesh((b, h), (b - 2 * wall, h - 2 * wall), L, ax, rect=True)
        return vo - vi, off, Io - Ii, {"kind": "Mesh", "points": pts, "faces": faces, "approx": "convexHull"}
    if t == "mesh":
        tris = read_stl(base_dir / g["file"], g.get("scale", 1.0))
        v, cen, I = mesh_props(tris)
        flat = tris.reshape(-1, 3)
        uniq, inv = np.unique(np.round(flat, 9), axis=0, return_inverse=True)
        faces = [tuple(int(i) for i in inv.reshape(-1)[k:k + 3]) for k in range(0, len(inv.reshape(-1)), 3)]
        return v, off + cen, I, {"kind": "Mesh", "points": [tuple(p) for p in uniq], "faces": faces,
                                 "approx": g.get("approx", "convexDecomposition"), "mesh_offset": off}
    raise ValueError(f"unknown geom type {t}")


def principal(I):
    w, V = np.linalg.eigh(I)
    if np.linalg.det(V) < 0:
        V[:, 0] *= -1
    q = Gf.Matrix3d(*V.T.flatten().tolist()).ExtractRotation().GetQuat()  # rows of V.T = axes
    return w, Gf.Quatf(q)


# ---------- poses ----------
def rot_of(rot_deg):
    rx, ry, rz = rot_deg or (0, 0, 0)
    return Gf.Rotation(Gf.Vec3d(1, 0, 0), rx) * Gf.Rotation(Gf.Vec3d(0, 1, 0), ry) * Gf.Rotation(Gf.Vec3d(0, 0, 1), rz)


def joint_frame(pose, anchor, Rw):
    """Joint frame (pos, quat) in a body frame; pose None means world."""
    if pose is None:
        return Gf.Vec3f(*anchor), Gf.Quatf(Rw.GetQuat())
    p, R = Gf.Vec3d(*pose["pos"]), rot_of(pose.get("rotDeg"))
    inv = R.GetInverse()
    return Gf.Vec3f(inv.TransformDir(Gf.Vec3d(*anchor) - p)), Gf.Quatf((Rw * inv).GetQuat())


def safe(name):
    s = "".join(ch if ch.isalnum() or ch == "_" else "_" for ch in name)
    return s if s and not s[0].isdigit() else "_" + s


# ---------- main build ----------
def build(twin, mats, base_dir):
    stage = Usd.Stage.CreateInMemory()
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)
    UsdPhysics.SetStageKilogramsPerUnit(stage, 1.0)
    root_path = Sdf.Path("/" + safe(twin.get("name", "Twin")))
    root = UsdGeom.Xform.Define(stage, root_path).GetPrim()
    stage.SetDefaultPrim(root)
    root.CreateAttribute("twin:schema", Sdf.ValueTypeNames.String, custom=True).Set(str(twin.get("twin", "1.0")))
    root.CreateAttribute("twin:variants", Sdf.ValueTypeNames.String, custom=True).Set(json.dumps(twin.get("_variants", {})))
    if twin.get("articulation"):
        UsdPhysics.ArticulationRootAPI.Apply(root)
    scene = UsdPhysics.Scene.Define(stage, root_path.AppendChild("PhysicsScene"))
    scene.CreateGravityDirectionAttr(Gf.Vec3f(0, 0, -1))
    scene.CreateGravityMagnitudeAttr(9.81)

    all_mats = {k: v for k, v in mats.items() if isinstance(v, dict) and "density" in v}
    all_mats.update(twin.get("materials", {}))
    contact = {**mats.get("contact_default", {}), **twin.get("contact", {})}
    looks, pmats = {}, {}

    def visual(mid):
        if mid not in looks:
            m = all_mats[mid]
            mat = UsdShade.Material.Define(stage, root_path.AppendPath(f"Looks/{safe(mid)}"))
            sh = UsdShade.Shader.Define(stage, mat.GetPath().AppendChild("PreviewSurface"))
            sh.CreateIdAttr("UsdPreviewSurface")
            sh.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*m.get("color", [0.6, 0.6, 0.6])))
            metal = m.get("E", 0) > 50e9
            sh.CreateInput("metallic", Sdf.ValueTypeNames.Float).Set(1.0 if metal else 0.0)
            sh.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(0.35 if metal else 0.6)
            mat.CreateSurfaceOutput().ConnectToSource(sh.ConnectableAPI(), "surface")
            looks[mid] = mat
        return looks[mid]

    def physmat(mid, override):
        key = (mid, json.dumps(override, sort_keys=True))
        if key not in pmats:
            c = {**contact, **(override or {})}
            mat = UsdShade.Material.Define(stage, root_path.AppendPath(f"PhysicsMaterials/{safe(mid)}_{len(pmats)}"))
            api = UsdPhysics.MaterialAPI.Apply(mat.GetPrim())
            api.CreateStaticFrictionAttr(float(c["staticFriction"]))
            api.CreateDynamicFrictionAttr(float(c["dynamicFriction"]))
            api.CreateRestitutionAttr(float(c["restitution"]))
            api.CreateDensityAttr(float(all_mats[mid]["density"]))
            pmats[key] = mat
        return pmats[key]

    poses, report = {}, {"parts": [], "variants": twin.get("_variants", {})}
    tot_m, tot_mc, mov_m = 0.0, np.zeros(3), 0.0
    for part in twin["parts"]:
        pid, mid = part["id"], part["material"]
        if mid not in all_mats:
            sys.exit(f"part {pid}: unknown material {mid}")
        rho = all_mats[mid]["density"]
        vol, com, Iu, spec = geom_props(part["geom"], base_dir)
        mass, msrc = rho * vol, "computed"
        if part.get("mass") and part["mass"].get("value") is not None:
            mass, msrc = float(part["mass"]["value"]), part["mass"].get("src", "assumed")
        I = Iu * (mass / vol)
        pose = part.get("pose", {"pos": [0, 0, 0]})
        poses[pid] = pose
        body = part.get("body", "dynamic")

        xf = UsdGeom.Xform.Define(stage, root_path.AppendPath(f"Parts/{safe(pid)}"))
        xf.AddTranslateOp().Set(Gf.Vec3d(*pose["pos"]))
        if pose.get("rotDeg"):
            xf.AddRotateXYZOp().Set(Gf.Vec3f(*pose["rotDeg"]))
        prim = xf.GetPrim()
        for k, typ, val in (("twin:partId", Sdf.ValueTypeNames.String, pid), ("twin:material", Sdf.ValueTypeNames.String, mid),
                            ("twin:massSrc", Sdf.ValueTypeNames.String, msrc), ("twin:materialSrc", Sdf.ValueTypeNames.String, all_mats[mid].get("src", "assumed")),
                            ("twin:volume", Sdf.ValueTypeNames.Double, float(vol)), ("twin:body", Sdf.ValueTypeNames.String, body)):
            prim.CreateAttribute(k, typ, custom=True).Set(val)
        UsdSemantics.LabelsAPI.Apply(prim, "class").CreateLabelsAttr([part.get("label", pid)])

        if body != "fixed":
            rb = UsdPhysics.RigidBodyAPI.Apply(prim)
            if body == "kinematic":
                rb.CreateKinematicEnabledAttr(True)
            mapi = UsdPhysics.MassAPI.Apply(prim)
            diag, q = principal(I)
            mapi.CreateMassAttr(float(mass))
            mapi.CreateCenterOfMassAttr(Gf.Vec3f(*com))
            mapi.CreateDiagonalInertiaAttr(Gf.Vec3f(*diag))
            mapi.CreatePrincipalAxesAttr(q)

        gpath = prim.GetPath().AppendChild("geom")
        k = spec["kind"]
        if k == "Cube":
            g = UsdGeom.Cube.Define(stage, gpath)
            g.CreateSizeAttr(1.0)
            gx = UsdGeom.Xformable(g)
            if np.any(com):
                gx.AddTranslateOp().Set(Gf.Vec3d(*com))
            gx.AddScaleOp().Set(Gf.Vec3f(*spec["size"]))
        elif k in ("Cylinder", "Sphere"):
            g = (UsdGeom.Cylinder if k == "Cylinder" else UsdGeom.Sphere).Define(stage, gpath)
            g.CreateRadiusAttr(spec["radius"])
            if k == "Cylinder":
                g.CreateHeightAttr(spec["height"])
                g.CreateAxisAttr(spec["axis"])
            if np.any(com):
                UsdGeom.Xformable(g).AddTranslateOp().Set(Gf.Vec3d(*com))
        else:
            g = UsdGeom.Mesh.Define(stage, gpath)
            off = spec.get("mesh_offset", com)
            g.CreatePointsAttr(Vt.Vec3fArray([Gf.Vec3f(*(np.array(p) + off)) for p in spec["points"]]))
            g.CreateFaceVertexCountsAttr(Vt.IntArray([len(f) for f in spec["faces"]]))
            g.CreateFaceVertexIndicesAttr(Vt.IntArray([i for f in spec["faces"] for i in f]))
            g.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
            mc = UsdPhysics.MeshCollisionAPI.Apply(g.GetPrim())
            mc.CreateApproximationAttr(part.get("collision", spec["approx"]))
        g.CreateExtentAttr(UsdGeom.Boundable.ComputeExtentFromPlugins(g, Usd.TimeCode.Default()))
        g.CreateDisplayColorAttr([Gf.Vec3f(*all_mats[mid].get("color", [0.6, 0.6, 0.6]))])
        if part.get("collision", "auto") != "none":
            UsdPhysics.CollisionAPI.Apply(g.GetPrim())
        bind = UsdShade.MaterialBindingAPI.Apply(g.GetPrim())
        bind.Bind(visual(mid))
        bind.Bind(physmat(mid, part.get("contact")), UsdShade.Tokens.weakerThanDescendants, "physics")

        R = rot_of(pose.get("rotDeg"))
        wcom = np.array(pose["pos"]) + np.array(R.TransformDir(Gf.Vec3d(*com)))
        tot_m += mass
        tot_mc += mass * wcom
        if body != "fixed":
            mov_m += mass
        report["parts"].append({"id": pid, "material": mid, "volume_m3": vol, "mass_kg": mass, "mass_src": msrc,
                                "material_src": all_mats[mid].get("src", "assumed"), "com_world_m": wcom.round(6).tolist(),
                                "inertia_diag_kgm2": [float(x) for x in np.linalg.eigvalsh(I)]})

    for j in twin.get("joints", []):
        typ = j["type"]
        cls = {"revolute": UsdPhysics.RevoluteJoint, "prismatic": UsdPhysics.PrismaticJoint, "fixed": UsdPhysics.FixedJoint}[typ]
        jt = cls.Define(stage, root_path.AppendPath(f"Joints/{safe(j['id'])}"))
        axis = np.array(j.get("axis", [1, 0, 0]), float)
        Rw = Gf.Rotation(Gf.Vec3d(1, 0, 0), Gf.Vec3d(*(axis / np.linalg.norm(axis))))
        parent = j.get("parent")
        pfixed = parent is None or next(p for p in twin["parts"] if p["id"] == parent).get("body") == "fixed"
        if not pfixed:
            jt.CreateBody0Rel().SetTargets([root_path.AppendPath(f"Parts/{safe(parent)}")])
        jt.CreateBody1Rel().SetTargets([root_path.AppendPath(f"Parts/{safe(j['child'])}")])
        p0, q0 = joint_frame(None if pfixed else poses[parent], j["anchor"], Rw)
        p1, q1 = joint_frame(poses[j["child"]], j["anchor"], Rw)
        jt.CreateLocalPos0Attr(p0); jt.CreateLocalRot0Attr(q0)
        jt.CreateLocalPos1Attr(p1); jt.CreateLocalRot1Attr(q1)
        jt.GetPrim().CreateAttribute("twin:jointId", Sdf.ValueTypeNames.String, custom=True).Set(j["id"])
        if typ != "fixed":
            jt.CreateAxisAttr("X")
            if j.get("limits"):
                jt.CreateLowerLimitAttr(float(j["limits"][0]))
                jt.CreateUpperLimitAttr(float(j["limits"][1]))
            if j.get("drive"):
                d = j["drive"]
                drv = UsdPhysics.DriveAPI.Apply(jt.GetPrim(), "angular" if typ == "revolute" else "linear")
                drv.CreateTypeAttr("force")
                drv.CreateStiffnessAttr(float(d.get("stiffness", 0)))
                drv.CreateDampingAttr(float(d.get("damping", 0)))
                if d.get("maxForce") is not None:
                    drv.CreateMaxForceAttr(float(d["maxForce"]))
                drv.CreateTargetPositionAttr(float(d.get("target", 0)))

    report["total_mass_kg"] = tot_m
    report["moving_mass_kg"] = mov_m
    report["cog_world_m"] = (tot_mc / tot_m).round(6).tolist() if tot_m else None
    return stage, report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("twin")
    ap.add_argument("-o", "--out", default=None)
    ap.add_argument("--materials", default=str(HERE.parent / "assets" / "materials.json"))
    ap.add_argument("--variant", action="append", default=[], help="name=option")
    ap.add_argument("--report", default=None, help="write mass/CoG report JSON here")
    ap.add_argument("--usdc", action="store_true", help="also write binary .usdc")
    a = ap.parse_args()
    src = Path(a.twin)
    twin = json.loads(src.read_text())
    mats = json.loads(Path(a.materials).read_text())
    twin = apply_variants(twin, dict(s.split("=", 1) for s in a.variant))
    stage, report = build(twin, mats, src.parent)
    out = Path(a.out or src.with_suffix(".usda"))
    stage.GetRootLayer().Export(str(out))
    print(f"wrote {out}")
    if a.usdc:
        stage.GetRootLayer().Export(str(out.with_suffix(".usdc")))
        print(f"wrote {out.with_suffix('.usdc')}")
    if a.report:
        Path(a.report).write_text(json.dumps(report, indent=2))
        print(f"wrote {a.report}")
    print(f"total mass {report['total_mass_kg']:.3f} kg, moving {report['moving_mass_kg']:.3f} kg, CoG {report['cog_world_m']}")


if __name__ == "__main__":
    main()
