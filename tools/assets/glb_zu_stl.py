#!/usr/bin/env python3
"""STL-Zwillinge fuer alle Modelle: models/**/*.glb -> models/stl/*.stl

Auftrag des Besitzers (22.12.2026): «speichere alle stl nur».
Die STL tragen nur die Form (keine Farben, Texturen, Bewegungen) und folgen der
Ablage der vorhandenen Dateien: Meter, Hoehe in Z (x, -z, y aus dem GLB),
Knotenlage eingerechnet, Figuren in der Grundhaltung der Datei.

  python3 tools/assets/glb_zu_stl.py            nur fehlende STL erzeugen
  python3 tools/assets/glb_zu_stl.py --pruefen  vorhandene STL gegen ihr GLB messen

Ueberschreibt nie eine vorhandene Datei. Braucht numpy.
"""
import json
import os
import struct
import sys

import numpy as np

WURZEL = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GLB = os.path.join(WURZEL, "models")
STL = os.path.join(GLB, "stl")
TYP = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
TEILE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def lies(pfad):
    """GLB in (JSON, Binaerblock) zerlegen."""
    roh = open(pfad, "rb").read()
    if roh[:4] != b"glTF":
        raise ValueError("kein GLB")
    n = struct.unpack_from("<I", roh, 12)[0]
    daten = json.loads(roh[20:20 + n])
    ab = 20 + n
    laenge = struct.unpack_from("<I", roh, ab)[0] if len(roh) > ab else 0
    return daten, roh[ab + 8:ab + 8 + laenge]


def feld(j, block, nr):
    """Accessor als float- oder Ganzzahlfeld (n, Teile); quantisierte Werte entpackt."""
    a = j["accessors"][nr]
    if "sparse" in a:
        raise ValueError("sparse Accessor")
    teile = TEILE[a["type"]]
    art = np.dtype(TYP[a["componentType"]])
    if "bufferView" not in a:
        return np.zeros((a["count"], teile), "<f4")
    sicht = j["bufferViews"][a["bufferView"]]
    ab = sicht.get("byteOffset", 0) + a.get("byteOffset", 0)
    schritt = sicht.get("byteStride") or art.itemsize * teile
    if schritt == art.itemsize * teile:
        werte = np.frombuffer(block, art, a["count"] * teile, ab).reshape(-1, teile)
    else:
        werte = np.ndarray((a["count"], teile), art, block, ab, (schritt, art.itemsize)).copy()
    if a.get("normalized"):
        werte = werte.astype("f8") / np.iinfo(art).max
        werte = np.maximum(werte, -1)
    return werte


def matrix(k):
    if "matrix" in k:
        return np.array(k["matrix"], "f8").reshape(4, 4).T
    m = np.eye(4)
    x, y, z, w = k.get("rotation", (0, 0, 0, 1))
    m[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                 [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                 [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    m[:3, :3] *= np.array(k.get("scale", (1, 1, 1)), "f8")
    m[:3, 3] = k.get("translation", (0, 0, 0))
    return m


def dreiecke(pfad):
    """Alle Dreiecke der Szene in Weltlage, als (n, 3, 3) im GLB-Achsensystem."""
    j, block = lies(pfad)
    knoten = j.get("nodes", [])
    welt = {}
    szene = j.get("scenes", [{}])[j.get("scene", 0)].get("nodes")
    if szene is None:
        kinder = {c for k in knoten for c in k.get("children", [])}
        szene = [i for i in range(len(knoten)) if i not in kinder]
    stapel = [(i, np.eye(4)) for i in szene]
    while stapel:
        i, oben = stapel.pop()
        welt[i] = oben @ matrix(knoten[i])
        stapel += [(c, welt[i]) for c in knoten[i].get("children", [])]
    alle = []
    for i in sorted(welt):
        k = knoten[i]
        if "mesh" not in k:
            continue
        haut = j["skins"][k["skin"]] if "skin" in k else None
        for p in j["meshes"][k["mesh"]]["primitives"]:
            if p.get("mode", 4) != 4:
                continue
            ort = feld(j, block, p["attributes"]["POSITION"]).astype("f8")
            ort = np.c_[ort, np.ones(len(ort))]
            if haut and "JOINTS_0" in p["attributes"]:
                n = len(haut["joints"])
                bind = (feld(j, block, haut["inverseBindMatrices"]).reshape(n, 4, 4).transpose(0, 2, 1)
                        if "inverseBindMatrices" in haut else np.repeat(np.eye(4)[None], n, 0))
                gelenk = np.array([welt.get(g, np.eye(4)) for g in haut["joints"]]) @ bind
                nr = feld(j, block, p["attributes"]["JOINTS_0"]).astype(int)
                gew = feld(j, block, p["attributes"]["WEIGHTS_0"]).astype("f8")
                gew = gew / np.maximum(gew.sum(1, keepdims=True), 1e-9)
                ort = np.einsum("vj,vjab,vb->va", gew, gelenk[nr], ort)
                gedreht = False
            else:
                ort = ort @ welt[i].T
                gedreht = np.linalg.det(welt[i][:3, :3]) < 0
            ort = ort[:, :3]
            idx = (feld(j, block, p["indices"]).astype(int).ravel() if "indices" in p
                   else np.arange(len(ort)))
            d = ort[idx[:len(idx) // 3 * 3].reshape(-1, 3)]
            alle.append(d[:, ::-1] if gedreht else d)
    return np.concatenate(alle) if alle else np.zeros((0, 3, 3))


def schreibe(pfad, d):
    d = np.stack([d[..., 0], -d[..., 2], d[..., 1]], -1).astype("<f4")
    n = np.cross(d[:, 1] - d[:, 0], d[:, 2] - d[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    aus = np.zeros(len(d), np.dtype([("n", "<f4", 3), ("d", "<f4", (3, 3)), ("a", "<u2")]))
    aus["n"], aus["d"] = n, d
    kopf = b"aban-news-landing " + os.path.basename(pfad).encode()
    with open(pfad, "xb") as f:
        f.write(kopf[:80].ljust(80, b"\0") + struct.pack("<I", len(d)) + aus.tobytes())


def lies_stl(pfad):
    roh = open(pfad, "rb").read()
    n = struct.unpack_from("<I", roh, 80)[0]
    if len(roh) != 84 + 50 * n:
        raise ValueError("Laenge passt nicht")
    art = np.dtype([("n", "<f4", 3), ("d", "<f4", (3, 3)), ("a", "<u2")])
    return np.frombuffer(roh, art, n, 84)["d"]


def kasten(d):
    p = d.reshape(-1, 3)
    return p.min(0), p.max(0)


def modelle():
    """Name -> GLB-Pfad, auch aus Unterordnern; doppelte Namen waeren ein Fehler."""
    aus = {}
    for ordner, _, dateien in os.walk(GLB):
        for f in dateien:
            if f.endswith(".glb"):
                if f[:-4] in aus:
                    raise SystemExit("Name doppelt: " + f)
                aus[f[:-4]] = os.path.join(ordner, f)
    return dict(sorted(aus.items()))


def pruefen(namen, glb):
    """Messgeraet-Probe: vorhandene STL (aus Blender) gegen die eigene Rechnung."""
    gleich = anders = 0
    for name in namen:
        ist = lies_stl(os.path.join(STL, name + ".stl"))
        d = dreiecke(glb[name])
        soll = np.stack([d[..., 0], -d[..., 2], d[..., 1]], -1)
        (a0, a1), (b0, b1) = kasten(ist), kasten(soll)
        weit = max(np.abs(a0 - b0).max(), np.abs(a1 - b1).max())
        if weit < 0.02 and len(ist) == len(d):
            gleich += 1
        else:
            anders += 1
            print(f"  anders: {name}: Dreiecke {len(ist)}/{len(d)}, Kasten bis {weit:.3f} m")
    print(f"geprueft {gleich + anders}, gleich {gleich}, anders {anders}")
    return anders


def main():
    glb = modelle()
    da = {f[:-4] for f in os.listdir(STL) if f.endswith(".stl")}
    if "--pruefen" in sys.argv:
        namen = [n for n in glb if n in da]
        teil = [a for a in sys.argv if a.startswith("--teil=")]
        if teil:
            i, n = map(int, teil[0][7:].split("/"))
            namen = namen[i::n]
        return 1 if pruefen(namen, glb) else 0
    neu = byte = 0
    for name in glb:
        if name in da:
            continue
        d = dreiecke(glb[name])
        if not len(d) or not np.isfinite(d).all():
            print("  uebersprungen (keine brauchbare Form):", name)
            continue
        ziel = os.path.join(STL, name + ".stl")
        schreibe(ziel, d)
        neu += 1
        byte += os.path.getsize(ziel)
    print(f"neu {neu} STL, {byte / 1e6:.1f} MB, vorher {len(da)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
