# -*- coding: utf-8 -*-
"""size_scale.py -- Zieldichte je Patch aus der Patchgroesse (PREFIX.patchscale).

Eigene Erweiterung (2026-11-27), wie curv_scale.py zwischen den beiden
Stufen von run_quadwild.sh (-sizescale K): grosse Patches werden feiner
unterteilt, damit in ihnen keine sehr grossen Vierecke entstehen.

Mass je Patch: Groesse in Zielkanten, s_p = sqrt(Flaeche_p) / t, mit der
Zielkante t (scale x mittlere Kantenlaenge des Netzes, wie in
quad_from_patches). Bezug ist der Median s_med ueber alle Patches:

    Faktor = max(MIN_FACTOR, 1 / (1 + K x max(0, s_p / s_med - 1)))

Patches bis zur Mediangroesse behalten 1, groessere werden feiner, ein
doppelt so grosser Patch mit K = 1 bekommt 1/2. Liegt schon eine
.patchscale-Datei vor (-patchscale, -curvscale), werden die Faktoren
multipliziert.

Aufruf: size_scale.py PREFIX --strength K --scale S [--min-factor 0.4]
"""
import argparse
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from curv_scale import read_obj  # noqa: E402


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
    area = 0.5 * np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1)
    size = np.sqrt(np.bincount(patch, weights=area, minlength=n)) / t
    ref = float(np.median(size))
    factor = np.maximum(a.min_factor, 1.0 / (1.0 + a.strength * np.maximum(size / ref - 1.0, 0.0)))
    out = pre.with_suffix(".patchscale")
    if out.exists():
        old = out.read_text().split()
        if int(old[0]) == n:
            factor *= np.array([float(x) for x in old[1:1 + n]])
            print(f"size_scale: multiplied with the existing {out.name}")
    out.write_text(f"{n}\n" + "".join(f"{x:.6f}\n" for x in factor))
    print(f"size_scale: {n} patches, target edge {t:.4g}, patch size median {ref:.2f} max {size.max():.2f} "
          f"target edges; factor {factor.min():.2f} .. {factor.max():.2f}, "
          f"{int((factor < 0.95).sum())} patches finer than 0.95")
    return 0


if __name__ == "__main__":
    sys.exit(main())
