import json, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from siakad_sim import simulate

SEEDS = [11, 22, 33, 44, 55]
R = json.load(open("results.json"))

# skenario tambahan: S2 + SSD
extra = {str(n): [simulate("closed", n, seed=s, d_disk=0.05 * 0.60 * 0.40) for s in SEEDS] for n in (400, 500)}
R["scen"]["S6 S2 + SSD"] = extra
json.dump(R, open("results.json", "w"))

plt.rcParams.update({"font.family": "serif", "font.serif": ["Liberation Serif", "Times New Roman", "DejaVu Serif"],
                     "font.size": 10, "axes.edgecolor": "black", "axes.labelcolor": "black",
                     "xtick.color": "black", "ytick.color": "black", "text.color": "black",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False})

def mean(rows, k): return float(np.mean([x[k] for x in rows]))

# ---------- analitik M/M/c + M/M/1 ----------
def erlang_c(c, a):
    s = sum(a ** k / math.factorial(k) for k in range(c))
    top = a ** c / math.factorial(c) * c / (c - a)
    return top / (s + top)

def analytic(lam, d_cpu=0.10, c=4, d_disk=0.05):
    mu = 1 / d_cpu; a = lam / mu
    r_cpu = d_cpu + erlang_c(c, a) / (c * mu - lam)
    r_disk = d_disk / (1 - lam * d_disk)
    return r_cpu + r_disk

# ---------- Gambar 1: kurva utilisasi-latensi (model terbuka) ----------
op = R["open"]
lam = [rows[0]["load"] for rows in op]
u = [mean(rows, "U_disk") * 100 for rows in op]
rm = [mean(rows, "R_mean") for rows in op]
p95 = [mean(rows, "p95") for rows in op]
p99 = [mean(rows, "p99") for rows in op]
lg = np.linspace(1, 19.3, 200)
fig, ax = plt.subplots(figsize=(6.0, 3.4), dpi=300)
ax.plot([l * 0.05 * 100 for l in lg], [analytic(l) for l in lg], color="black", lw=1, ls="--", label="Rata-rata, analitik (M/M/4 + M/M/1)")
ax.plot(u, rm, color="black", marker="o", ms=4, lw=0, label="Rata-rata, simulasi")
ax.plot(u, p95, color="black", marker="s", ms=4, lw=1, label="p95, simulasi")
ax.plot(u, p99, color="black", marker="^", ms=4, lw=1, ls=":", label="p99, simulasi")
ax.axhline(2.0, color="black", lw=0.8, ls="-.")
ax.text(3, 2.08, "sasaran p95 = 2 s", fontsize=8)
ax.set_xlabel("Utilisasi cakram basis data (%)"); ax.set_ylabel("Waktu respons (detik)")
ax.set_ylim(0, 4.6); ax.set_xlim(0, 100)
ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(0.0, 0.93))
fig.tight_layout(); fig.savefig("fig1.png"); plt.close(fig)

# ---------- Gambar 2: respons vs jumlah pengguna (model tertutup) ----------
cl = R["closed"]
N = [rows[0]["load"] for rows in cl]
fig, ax = plt.subplots(figsize=(6.0, 3.4), dpi=300)
ax.plot(N, [mean(r, "p50") for r in cl], color="black", marker="o", ms=4, lw=1, label="p50")
ax.plot(N, [mean(r, "p95") for r in cl], color="black", marker="s", ms=4, lw=1, ls="--", label="p95")
ax.plot(N, [mean(r, "p99") for r in cl], color="black", marker="^", ms=4, lw=1, ls=":", label="p99")
ax.axhline(10, color="black", lw=0.8, ls="-.")
ax.text(52, 10.4, "keluhan mahasiswa: 10 s", fontsize=8)
ax.axhline(15, color="black", lw=0.8, ls="-.")
ax.text(52, 15.4, "batas waktu gerbang: 15 s", fontsize=8)
ax.axvline(203, color="black", lw=0.8, ls=(0, (1, 3)))
ax.text(207, 21.0, "N* = 203", fontsize=8)
ax.set_xlabel("Jumlah pengguna aktif serentak (N)"); ax.set_ylabel("Waktu respons (detik)")
ax.set_xlim(0, 620); ax.set_ylim(0, 24)
ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(0.0, 1.02))
fig.tight_layout(); fig.savefig("fig2.png"); plt.close(fig)

# ---------- Gambar 3: throughput vs N + batas operasional ----------
fig, ax = plt.subplots(figsize=(6.0, 3.2), dpi=300)
ax.plot(N, [mean(r, "X") for r in cl], color="black", marker="o", ms=4, lw=0, label="Throughput terukur (simulasi)")
Ng = np.linspace(0, 620, 300)
ax.plot(Ng, np.minimum(Ng / (0.15 + 10), 20), color="black", lw=1, ls="--", label="Batas atas: min(N/(D+Z), 1/Dmaks)")
ax.set_xlabel("Jumlah pengguna aktif serentak (N)"); ax.set_ylabel("Throughput (permintaan/detik)")
ax.set_xlim(0, 620); ax.set_ylim(0, 24)
ax.legend(frameon=False, fontsize=8, loc="lower right")
fig.tight_layout(); fig.savefig("fig3.png"); plt.close(fig)

# ---------- Gambar 4: perbandingan skenario p95 pada N = 400 ----------
order = ["S0 Kondisi awal", "S1 Peladen baru (CPU 8 inti)", "S2 Indeks + optimasi kueri (-40%)",
         "S3 S2 + cache data referensi (-20%)", "S4 SSD saja (x0,4)", "S5 S3 + SSD"]
labels = ["S0\nAwal", "S1\nPeladen\nbaru", "S2\nIndeks", "S3\nIndeks+\ncache", "S4\nSSD\nsaja", "S5\nIndeks+cache\n+SSD"]
vals = [mean(R["scen"][k]["400"], "p95") for k in order]
fig, ax = plt.subplots(figsize=(6.0, 3.4), dpi=300)
hatches = ["", "////", "xx", "..", "\\\\\\\\", "++"]
bars = ax.bar(range(len(vals)), vals, color="white", edgecolor="black", lw=1)
for b, h in zip(bars, hatches):
    b.set_hatch(h)
for i, v in enumerate(vals):
    ax.text(i, v + 0.25, f"{v:.1f}".replace(".", ","), ha="center", fontsize=8)
ax.axhline(2.0, color="black", lw=0.8, ls="-.")
ax.text(5.45, 2.3, "sasaran 2 s", fontsize=8, ha="right")
ax.set_xticks(range(len(vals))); ax.set_xticklabels(labels, fontsize=8)
ax.set_ylabel("p95 waktu respons (detik), N = 400"); ax.set_ylim(0, 14)
fig.tight_layout(); fig.savefig("fig4.png"); plt.close(fig)

# ---------- Ringkasan angka ----------
for name, d in R["scen"].items():
    for n, rows in d.items():
        print(name, n, round(mean(rows, "X"), 2), round(mean(rows, "p50"), 2), round(mean(rows, "p95"), 2),
              round(mean(rows, "p99"), 2), round(mean(rows, "fail_pct"), 2), round(mean(rows, "U_cpu"), 3), round(mean(rows, "U_disk"), 3))
print([round(analytic(l), 3) for l in lam])
print([round(mean(r, "R_mean"), 3) for r in op])
