"""STL'de açık kenar (delik) var mı: her kenar tam iki üçgende kullanılmalı."""
import sys
import numpy as np
for path in sys.argv[1:]:
    d = np.fromfile(path, dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")], offset=84)
    v = np.round(d["v"].reshape(-1, 3), 4)
    _, idx = np.unique(v, axis=0, return_inverse=True)
    t = idx.reshape(-1, 3)
    e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1)
    _, c = np.unique(e, axis=0, return_counts=True)
    print(f"{path.split('/')[-1]:22s} açık kenar: {(c == 1).sum()}")
