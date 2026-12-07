import json
import numpy as np
from siakad_sim import simulate

SEEDS = [11, 22, 33, 44, 55]
out = {}

# 1. Model terbuka: sapuan laju kedatangan (kurva utilisasi-latensi)
lams = [2, 4, 6, 8, 10, 12, 14, 16, 17, 18, 19]
out["open"] = [[simulate("open", l, seed=s, t_end=4000, warm=400) for s in SEEDS] for l in lams]

# 2. Model tertutup: sapuan jumlah pengguna serentak (Z = 10 s)
Ns = [50, 100, 150, 200, 250, 300, 350, 400, 450, 500, 600]
out["closed"] = [[simulate("closed", n, seed=s) for s in SEEDS] for n in Ns]

# 3. Skenario penalaan pada N = 400 dan N = 500
scen = {
    "S0 Kondisi awal":                     dict(),
    "S1 Peladen baru (CPU 8 inti)":        dict(cores=8),
    "S2 Indeks + optimasi kueri (-40%)":   dict(d_disk=0.05 * 0.60),
    "S3 S2 + cache data referensi (-20%)": dict(d_disk=0.05 * 0.60 * 0.80),
    "S4 SSD saja (x0,4)":                  dict(d_disk=0.05 * 0.40),
    "S5 S3 + SSD":                         dict(d_disk=0.05 * 0.60 * 0.80 * 0.40),
}
out["scen"] = {}
for name, kw in scen.items():
    out["scen"][name] = {str(n): [simulate("closed", n, seed=s, **kw) for s in SEEDS]
                         for n in (400, 500)}
out["scen_params"] = {k: v for k, v in scen.items()}

json.dump(out, open("results.json", "w"))
print("selesai")
