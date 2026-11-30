# -*- coding: utf-8 -*-
"""curv_scale.py -- Zieldichte je Patch aus der Kruemmung (PREFIX.patchscale).

Eigene Erweiterung (2026-11-25). Laeuft zwischen den beiden Stufen von
run_quadwild.sh (-curvscale K), nachdem der Tracer die Patches festgelegt
hat, und schreibt die Faktordatei, die quad_from_patches neben dem Netz
sucht (siehe -patchscale): erste Zeile die Patchzahl, dann ein Faktor je
Patch. Faktor < 1 macht den Patch feiner.

Mass je Patch: mittlere Normalendrehung pro Laenge,

    kappa_p = Summe ueber innere Kanten |Diederwinkel| x Kantenlaenge / Flaeche_p

(Kanten zwischen zwei Dreiecken desselben Patches; die Featurekanten sind
Patchgrenzen und zaehlen nicht). Dimensionslos mit der Zielkante t
(scale x mittlere Kantenlaenge des Netzes, wie in quad_from_patches):
kappa_p x t ist der Winkel, um den sich die Flaeche je Zielkante dreht.

    Faktor = max(MIN_FACTOR, 1 / (1 + K x max(0, kappa_p x t - flach)))

flach ist das 10. Perzentil von kappa_p x t ueber alle Patches: die
flachsten Patches behalten 1, gekruemmtere werden feiner. (Ohne diesen
Abzug wurde auf plate_175_quadsplit_remesh001 jeder Patch feiner, Median
kappa x t 0.39, also nur das ganze Netz dichter.) Liegt schon eine
.patchscale-Datei vor (-patchscale), werden die Faktoren multipliziert.

Aufruf: curv_scale.py PREFIX --strength K --scale S [--min-factor 0.4]
"""
import argparse
import pathlib
import sys

import numpy as np


def read_obj(path):
    V, F = [], []
    for line in open(path, encoding="utf-8", errors="replace"):
        t = line.split()
        if t and t[0] == "v":
            V.append([float(x) for x in t[1:4]])
        elif t and t[0] == "f":
            F.append([int(x.split("/")[0]) - 1 for x in t[1:4]])
    return np.array(V), np.array(F, dtype=np.int64)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("prefix")
    p.add_argument("--strength", type=float, required=True)
    p.add_argument("--scale", type=float, required=True)
    p.add_argument("--min-factor", type=float, default=0.4)
    a = p.parse_args(argv)
    pre = pathlib.Path(a.prefix)
    V, F = read_obj(pre.with_suffix(".obj"))
    lines = pre.with_suffix(".patch").read_text().split()
    patch = np.array([int(x) for x in lines[1:1 + int(lines[0])]])
    n = int(patch.max()) + 1
    e = np.sort(F[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1)
    t = a.scale * float(np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1).mean())
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    area = 0.5 * np.linalg.norm(fn, axis=1)
    fn /= np.maximum(2.0 * area, 1e-30)[:, None]
    # inner edges: two faces of the same patch
    face_of = np.repeat(np.arange(len(F)), 3)
    key = e[:, 0] * len(V) + e[:, 1]
    order = np.argsort(key, kind="stable")
    k, fo = key[order], face_of[order]
    same = np.nonzero(k[1:] == k[:-1])[0]
    f0, f1 = fo[same], fo[same + 1]
    inner = patch[f0] == patch[f1]
    f0, f1 = f0[inner], f1[inner]
    ed = e[order][same][inner]
    ang = np.arccos(np.clip(np.einsum("ij,ij->i", fn[f0], fn[f1]), -1.0, 1.0))
    ln = np.linalg.norm(V[ed[:, 0]] - V[ed[:, 1]], axis=1)
    turn = np.bincount(patch[f0], weights=ang * ln, minlength=n)
    parea = np.bincount(patch, weights=area, minlength=n)
    kappa = turn / np.maximum(parea, 1e-30)
    flat = float(np.percentile(kappa * t, 10))     # the flattest patches keep factor 1
    factor = np.maximum(a.min_factor, 1.0 / (1.0 + a.strength * np.maximum(kappa * t - flat, 0.0)))
    out = pre.with_suffix(".patchscale")
    if out.exists():
        old = out.read_text().split()
        if int(old[0]) == n:
            factor *= np.array([float(x) for x in old[1:1 + n]])
            print(f"curv_scale: multiplied with the existing {out.name}")
    out.write_text(f"{n}\n" + "".join(f"{x:.6f}\n" for x in factor))
    print(f"curv_scale: {n} patches, target edge {t:.4g}, kappa x t median {np.median(kappa * t):.3f} "
          f"max {np.max(kappa * t):.3f}; factor {factor.min():.2f} .. {factor.max():.2f}, "
          f"{int((factor < 0.95).sum())} patches finer than 0.95")
    return 0


if __name__ == "__main__":
    sys.exit(main())
