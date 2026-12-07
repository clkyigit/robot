"""Havada kalan (gövdeye bağlı olmayan) ada var mı? Her parça için bağlı bileşen sayısı."""
import sys
import numpy as np
from scipy import ndimage
import robot_v5 as R
from robot_v4 import evaluate
for name in (sys.argv[1:] or list(R.PARTS)):
    fn, b, _ = R.PARTS[name]
    vol, _ = evaluate(fn, b, 0.5)
    lab, n = ndimage.label(vol < 0)
    sizes = sorted(np.bincount(lab.ravel())[1:], reverse=True)
    print(f"{name:12s} parça sayısı {n}  {'TAMAM' if n == 1 else 'ADA VAR: ' + str(sizes[:6])}", flush=True)
