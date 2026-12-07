#!/usr/bin/env python3
"""Simulasi peristiwa-diskret model SIAKAD: CPU aplikasi (c inti) -> cakram basis data (1 peladen).
Model terbuka (laju kedatangan lambda) dan model tertutup (N pengguna, waktu pikir Z)."""
import heapq, random, json, sys
import numpy as np

def simulate(mode, load, d_cpu=0.10, cores=4, d_disk=0.05, think=10.0,
             t_end=3000.0, warm=300.0, seed=1, timeout=15.0):
    rnd = random.Random(seed)
    ev = []            # (waktu, urut, jenis, id)
    seq = 0
    def push(t, kind, rid):
        nonlocal seq
        seq += 1
        heapq.heappush(ev, (t, seq, kind, rid))
    # keadaan stasiun
    cpu_busy = 0; cpu_q = []; disk_busy = False; disk_q = []
    start = {}                       # waktu masuk sistem tiap permintaan
    area = {"cpu_sys": 0.0, "cpu_wait": 0.0, "disk_sys": 0.0, "disk_wait": 0.0,
            "cpu_busy": 0.0, "disk_busy": 0.0, "think": 0.0}
    n_cpu_sys = 0; n_disk_sys = 0; n_thinking = 0
    last_t = 0.0
    resp = []; done_count = 0
    rid = 0
    def accumulate(t):
        nonlocal last_t
        if t > warm:
            dt = t - max(last_t, warm)
            if dt > 0:
                area["cpu_sys"] += n_cpu_sys * dt
                area["cpu_wait"] += len(cpu_q) * dt
                area["disk_sys"] += n_disk_sys * dt
                area["disk_wait"] += len(disk_q) * dt
                area["cpu_busy"] += cpu_busy * dt
                area["disk_busy"] += (1 if disk_busy else 0) * dt
                area["think"] += n_thinking * dt
        last_t = t
    if mode == "open":
        push(rnd.expovariate(load), "arr", -1)
    else:
        for _ in range(int(load)):
            n_thinking += 1
            push(rnd.expovariate(1.0 / think), "arr", -2)
    while ev:
        t, _, kind, r = heapq.heappop(ev)
        if t > t_end:
            break
        accumulate(t)
        if kind == "arr":
            if mode == "open":
                push(t + rnd.expovariate(load), "arr", -1)
            else:
                n_thinking -= 1
            rid += 1; r = rid; start[r] = t
            n_cpu_sys += 1
            if cpu_busy < cores:
                cpu_busy += 1
                push(t + rnd.expovariate(1.0 / d_cpu), "cpu_done", r)
            else:
                cpu_q.append(r)
        elif kind == "cpu_done":
            n_cpu_sys -= 1
            if cpu_q:
                nxt = cpu_q.pop(0)
                push(t + rnd.expovariate(1.0 / d_cpu), "cpu_done", nxt)
            else:
                cpu_busy -= 1
            n_disk_sys += 1
            if not disk_busy:
                disk_busy = True
                push(t + rnd.expovariate(1.0 / d_disk), "disk_done", r)
            else:
                disk_q.append(r)
        else:  # disk_done
            n_disk_sys -= 1
            if disk_q:
                nxt = disk_q.pop(0)
                push(t + rnd.expovariate(1.0 / d_disk), "disk_done", nxt)
            else:
                disk_busy = False
            s = start.pop(r)
            if s >= warm:
                resp.append(t - s)
            done_count += 1 if s >= warm else 0
            if mode == "closed":
                n_thinking += 1
                push(t + rnd.expovariate(1.0 / think), "arr", -2)
    accumulate(t_end)
    T = t_end - warm
    resp = np.array(resp)
    return {
        "mode": mode, "load": load, "seed": seed, "n": int(len(resp)),
        "X": len(resp) / T,
        "R_mean": float(resp.mean()),
        "p50": float(np.percentile(resp, 50)), "p95": float(np.percentile(resp, 95)),
        "p99": float(np.percentile(resp, 99)),
        "fail_pct": float((resp > timeout).mean() * 100),
        "U_cpu": area["cpu_busy"] / (cores * T), "U_disk": area["disk_busy"] / T,
        "Q_cpu": area["cpu_wait"] / T, "Q_disk": area["disk_wait"] / T,
        "L_cpu": area["cpu_sys"] / T, "L_disk": area["disk_sys"] / T,
        "N_think": area["think"] / T,
    }

if __name__ == "__main__":
    print(json.dumps(simulate("closed", 400, seed=1), indent=1))
