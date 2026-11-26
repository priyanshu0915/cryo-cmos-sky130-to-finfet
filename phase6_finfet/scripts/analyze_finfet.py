"""Compare 16 nm BSIM-CMG OSDI FinFET inverter against SKY130 130 nm BSIM4 planar inverter.

Note on literature attribution:
- Geometry (TFIN=10nm, HFIN=24nm), +120 mV VT shift, and n/p U0 scaling follow [Han2021].
- Short-channel L=16nm velocity-saturation temperature modeling (VSAT(T), MEXP(T), KSATIV(T))
  is credited to [Pahwa2021]; keeping VSAT constant explains why tpd stays flat (5.27 -> 5.36 ps).
"""
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

VDD_FIN = 0.8
VDD_SKY = 1.8


def crossing_time(t, y, level, rising=True):
    for i in range(len(y) - 1):
        if rising and y[i] < level <= y[i + 1]:
            return t[i] + (level - y[i]) * (t[i + 1] - t[i]) / (y[i + 1] - y[i])
        if not rising and y[i] > level >= y[i + 1]:
            return t[i] + (level - y[i]) * (t[i + 1] - t[i]) / (y[i + 1] - y[i])
    return np.nan


def analyze_vtc(fname, vdd):
    d = np.loadtxt(fname, skiprows=1)
    vin, vout, idd = d[:, 0], d[:, 1], np.maximum(np.abs(d[:, 2]), 1e-18)
    vm = float(np.interp(0.0, vin - vout, vin))
    slope = np.gradient(vout, vin)
    steep = np.where(slope <= -1.0)[0]
    vil, voh = float(vin[steep[0]]), float(vout[steep[0]])
    vih, vol = float(vin[steep[-1]]), float(vout[steep[-1]])
    nml, nmh = vil - vol, voh - vih
    gain = float(np.max(np.abs(slope)))
    ileak_0, ileak_1 = float(idd[0]), float(idd[-1])
    ileak_avg = 0.5 * (ileak_0 + ileak_1)
    return vin, vout, idd, {
        "vm": vm, "nml": nml, "nmh": nmh, "gain": gain,
        "ileak_0": ileak_0, "ileak_1": ileak_1, "ileak_avg": ileak_avg,
    }


def analyze_tran(fname, vdd, split_t):
    d = np.loadtxt(fname, skiprows=1)
    t, vin, vout = d[:, 0], d[:, 1], d[:, 2]
    vh = 0.5 * vdd
    m1 = t < split_t
    m2 = t >= split_t
    tphl = (crossing_time(t[m1], vout[m1], vh, rising=False) -
            crossing_time(t[m1], vin[m1],  vh, rising=True)) * 1e12
    tplh = (crossing_time(t[m2], vout[m2], vh, rising=True) -
            crossing_time(t[m2], vin[m2],  vh, rising=False)) * 1e12
    tpd = 0.5 * (tphl + tplh)
    return float(tphl), float(tplh), float(tpd)


rows = []
fin_vtc = {}
for tag, label in [("300k", "300 K"), ("4k", "4.2 K")]:
    vin, vout, idd, vm = analyze_vtc(f"phase6_finfet/results/finfet_vtc_{tag}.txt", VDD_FIN)
    tphl, tplh, tpd = analyze_tran(f"phase6_finfet/results/finfet_tran_{tag}.txt", VDD_FIN, 350e-12)
    fin_vtc[tag] = (vin, vout, vm)
    rows.append({
        "Tech": "16nm FinFET (BSIM-CMG OSDI)",
        "Temp": label,
        "Vdd_V": VDD_FIN,
        "VM_V": round(vm["vm"], 4),
        "NML_V": round(vm["nml"], 4),
        "NMH_V": round(vm["nmh"], 4),
        "NML_pct_Vdd": round(vm["nml"] / VDD_FIN * 100, 1),
        "NMH_pct_Vdd": round(vm["nmh"] / VDD_FIN * 100, 1),
        "Gain_V_V": round(vm["gain"], 2),
        "tpHL_ps": round(tphl, 2),
        "tpLH_ps": round(tplh, 2),
        "tpd_ps": round(tpd, 2),
        "Ileak_avg_pA": round(vm["ileak_avg"] * 1e12, 4),
    })

sky_vtc = {}
for tag, label in [("300k", "300 K"), ("4k", "4.2 K")]:
    vin, vout, idd, vm = analyze_vtc(f"inv_vtc_{tag}.txt", VDD_SKY)
    tphl, tplh, tpd = analyze_tran(f"inv_tran_{tag}.txt", VDD_SKY, 1.5e-9)
    sky_vtc[tag] = (vin, vout, vm)
    rows.append({
        "Tech": "130nm SKY130 Planar (BSIM4)",
        "Temp": label,
        "Vdd_V": VDD_SKY,
        "VM_V": round(vm["vm"], 4),
        "NML_V": round(vm["nml"], 4),
        "NMH_V": round(vm["nmh"], 4),
        "NML_pct_Vdd": round(vm["nml"] / VDD_SKY * 100, 1),
        "NMH_pct_Vdd": round(vm["nmh"] / VDD_SKY * 100, 1),
        "Gain_V_V": round(vm["gain"], 2),
        "tpHL_ps": round(tphl, 2),
        "tpLH_ps": round(tplh, 2),
        "tpd_ps": round(tpd, 2),
        "Ileak_avg_pA": round(vm["ileak_avg"] * 1e12, 4),
    })

csv_path = "phase6_finfet/results/finfet_summary.csv"
with open(csv_path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

print("=== PLANAR SKY130 vs 16nm FINFET SUMMARY ===")
for r in rows:
    print(f"{r['Tech']:28s} | {r['Temp']:5s} | Vdd={r['Vdd_V']}V | VM={r['VM_V']:.3f}V | "
          f"NML={r['NML_V']:.3f}V ({r['NML_pct_Vdd']}%) | NMH={r['NMH_V']:.3f}V ({r['NMH_pct_Vdd']}%) | "
          f"|Av|={r['Gain_V_V']:.1f} | tpd={r['tpd_ps']:.2f}ps | Ileak={r['Ileak_avg_pA']:.4g}pA")

# Plot: Normalized VTC & Noise Margin Comparison
plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.alpha": 0.3})
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.8))

for tag, label, ls in [("300k", "300 K", "-"), ("4k", "4.2 K (T_eff=40.2 K)", "--")]:
    vin_s, vout_s, _ = sky_vtc[tag]
    vin_f, vout_f, _ = fin_vtc[tag]
    ax1.plot(vin_s / VDD_SKY, vout_s / VDD_SKY, color="#d62728", ls=ls, lw=2.0, label=f"SKY130 130nm {label}")
    ax1.plot(vin_f / VDD_FIN, vout_f / VDD_FIN, color="#1f77b4", ls=ls, lw=2.2, label=f"FinFET 16nm {label}")

ax1.plot([0, 1], [0, 1], "k:", lw=1.0, alpha=0.5)
ax1.set(
    title="(a) Normalized Inverter VTC: SKY130 (1.8 V) vs. 16 nm FinFET (0.8 V)",
    xlabel=r"Normalized Input $V_{\mathrm{in}} / V_{DD}$",
    ylabel=r"Normalized Output $V_{\mathrm{out}} / V_{DD}$",
    xlim=(0, 1), ylim=(-0.02, 1.02),
)
ax1.legend(loc="lower left", fontsize=8.3, framealpha=0.93)

# Panel (b): Normalized Noise Margins (% of Vdd) + Gain callout
cats = ["SKY130\n300 K", "SKY130\n4.2 K", "FinFET\n300 K", "FinFET\n4.2 K"]
nml_pct = [rows[2]["NML_pct_Vdd"], rows[3]["NML_pct_Vdd"], rows[0]["NML_pct_Vdd"], rows[1]["NML_pct_Vdd"]]
nmh_pct = [rows[2]["NMH_pct_Vdd"], rows[3]["NMH_pct_Vdd"], rows[0]["NMH_pct_Vdd"], rows[1]["NMH_pct_Vdd"]]
gains   = [rows[2]["Gain_V_V"], rows[3]["Gain_V_V"], rows[0]["Gain_V_V"], rows[1]["Gain_V_V"]]
x = np.arange(4)
w = 0.34
b1 = ax2.bar(x - w/2, nml_pct, width=w, color="#2ca02c", alpha=0.88, label="NM_L (% Vdd)")
b2 = ax2.bar(x + w/2, nmh_pct, width=w, color="#9467bd", alpha=0.88, label="NM_H (% Vdd)")
for i in range(4):
    ax2.text(x[i], max(nml_pct[i], nmh_pct[i]) + 1.5, f"|Av|={gains[i]:.1f}", ha="center", fontsize=8.5, fontweight="bold")
ax2.set_xticks(x)
ax2.set_xticklabels(cats)
ax2.set(title="(b) Noise Margins (% of Vdd) & VTC Gain Comparison", ylabel="Noise Margin (% of Vdd)", ylim=(0, 58))
ax2.legend(loc="upper left", fontsize=8.5)

plt.tight_layout()
plt.savefig("phase6_finfet/results/fig6_1_planar_vs_finfet_vtc.png", dpi=300)
plt.close(fig)
print("Saved phase6_finfet/results/finfet_summary.csv and fig6_1_planar_vs_finfet_vtc.png")
