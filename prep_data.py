import json
import numpy as np

R = json.load(open("results.json"))

def f(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")

def mean(rows, k):
    return float(np.mean([x[k] for x in rows]))

out = {}

# Tabel data mentah: 5 replikasi, N = 400, kondisi awal
n400 = [rows for rows in R["closed"] if rows[0]["load"] == 400][0]
out["raw400"] = [[str(r["seed"]), f"{r['n']:,}".replace(",", "."), f(r["X"]), f(r["R_mean"]), f(r["p50"]), f(r["p95"]),
                  f(r["p99"]), f(r["U_cpu"] * 100, 1), f(r["U_disk"] * 100, 1), f(r["Q_disk"], 1)] for r in n400]
out["raw400"].append(["Rata-rata", "", f(mean(n400, "X")), f(mean(n400, "R_mean")), f(mean(n400, "p50")),
                      f(mean(n400, "p95")), f(mean(n400, "p99")), f(mean(n400, "U_cpu") * 100, 1),
                      f(mean(n400, "U_disk") * 100, 1), f(mean(n400, "Q_disk"), 1)])

# Sapuan N
rows = []
for r5 in R["closed"]:
    rows.append([str(r5[0]["load"]), f(mean(r5, "X")), f(mean(r5, "p50")), f(mean(r5, "p95")), f(mean(r5, "p99")),
                 f(mean(r5, "fail_pct"), 1), f(mean(r5, "U_cpu") * 100, 1), f(mean(r5, "U_disk") * 100, 1),
                 f(mean(r5, "Q_disk"), 1)])
out["sweepN"] = rows

# Sapuan lambda + analitik
import math
def erlang_c(c, a):
    s = sum(a ** k / math.factorial(k) for k in range(c))
    top = a ** c / math.factorial(c) * c / (c - a)
    return top / (s + top)
def analytic(lam, d_cpu=0.10, c=4, d_disk=0.05):
    mu = 1 / d_cpu; a = lam / mu
    return d_cpu + erlang_c(c, a) / (c * mu - lam) + d_disk / (1 - lam * d_disk)
rows = []
for r5 in R["open"]:
    lam = r5[0]["load"]
    rows.append([str(lam), f(mean(r5, "U_disk") * 100, 1), f(analytic(lam), 3), f(mean(r5, "R_mean"), 3),
                 f(mean(r5, "p50"), 3), f(mean(r5, "p95"), 3), f(mean(r5, "p99"), 3)])
out["sweepL"] = rows

# Skenario
order = ["S0 Kondisi awal", "S1 Peladen baru (CPU 8 inti)", "S2 Indeks + optimasi kueri (-40%)",
         "S3 S2 + cache data referensi (-20%)", "S4 SSD saja (x0,4)", "S5 S3 + SSD", "S6 S2 + SSD"]
names = ["S0 Kondisi awal", "S1 Peladen baru (CPU 8 inti)", "S2 Indeks dan optimasi kueri", "S3 S2 + cache data referensi",
         "S4 SSD saja", "S5 S3 + SSD", "S6 S2 + SSD"]
rows = []
for k, nm in zip(order, names):
    a = R["scen"][k]["400"]; b = R["scen"][k]["500"]
    rows.append([nm, f(mean(a, "X"), 1), f(mean(a, "p50")), f(mean(a, "p95")), f(mean(a, "p99")),
                 f(mean(a, "U_cpu") * 100, 0), f(mean(a, "U_disk") * 100, 0),
                 f(mean(b, "p95")), f(mean(b, "fail_pct"), 1)])
out["scen"] = rows

# angka untuk teks
b = n400
out["txt"] = {
    "X": f(mean(b, "X"), 2), "R": f(mean(b, "R_mean"), 2), "Zobs": f(mean(b, "N_think") / mean(b, "X"), 2),
    "Nlittle": f(mean(b, "X") * (mean(b, "R_mean") + mean(b, "N_think") / mean(b, "X")), 1),
    "Rdisk": f(mean(b, "L_disk") / mean(b, "X"), 2), "Ldisk": f(mean(b, "L_disk"), 1),
    "Qdisk": f(mean(b, "Q_disk"), 1), "Ucpu": f(mean(b, "U_cpu") * 100, 1), "Qcpu": f(mean(b, "Q_cpu"), 2),
}
l18 = [r for r in R["open"] if r[0]["load"] == 18][0]
out["txt"]["l18_X"] = f(mean(l18, "X"), 2)
out["txt"]["l18_L"] = f(mean(l18, "L_disk"), 2)
out["txt"]["l18_W"] = f(mean(l18, "L_disk") / mean(l18, "X"), 3)
out["txt"]["l18_U"] = f(mean(l18, "U_disk") * 100, 1)
json.dump(out, open("data.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(out["txt"], ensure_ascii=False))
print(out["scen"])
