import csv
import re
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

KB = 1.380649e-23
Q_E = 1.602176634e-19
VDD = 1.8
CL = 500e-15

TEMPS = [
    ("300k", "300 K", 300.0, 300.0, "#d62728"),
    ("77k",  "77 K",  77.0,  86.8,  "#2ca02c"),
    ("4k",   "4.2 K", 4.2,   40.2,  "#1f77b4"),
]


def parse_op(log_path, label):
    txt = open(log_path).read()
    pat = rf"=== \[{re.escape(label)}\] OP NODES & CORE CURRENT ===(.*?)(?==== \[(?!{re.escape(label)}\] DEVICE)|\Z)"
    m = re.search(pat, txt, re.S)
    vals = {}
    if m:
        for k, v in re.findall(r"([a-zA-Z0-9_.\[\]@()]+)\s*=\s*([+-]?[0-9.eE+-]+)", m.group(1)):
            vals[k] = float(v)
    return vals


def parse_ac(path):
    ac = np.loadtxt(path, skiprows=1)
    freq, av_mag, av_db, av_ph = ac[:, 0], ac[:, 1], ac[:, 2], ac[:, 3]
    idx_pk = int(np.argmax(av_db))
    av0_db = float(av_db[idx_pk])
    post_db, post_f = av_db[idx_pk:], freq[idx_pk:]
    f_3db = float(np.interp(av0_db - 3.0103, post_db[::-1], post_f[::-1])) if np.min(post_db) <= av0_db - 3.0103 else np.nan
    if av0_db > 0.0 and np.min(post_db) <= 0.0:
        ugbw = float(np.interp(0.0, post_db[::-1], post_f[::-1]))
        pm = 180.0 + float(np.interp(ugbw, freq, av_ph))
    else:
        ugbw, pm = np.nan, np.nan
    return freq, av_db, av_ph, av0_db, f_3db, ugbw, pm


def extract_icmr_bounds(vinp, vout, itail, thresh_v):
    err = np.abs(vout - vinp)
    it_nom = float(np.interp(1.15, vinp, itail))
    ok = (err <= thresh_v) & (np.abs(itail - it_nom) <= 0.15 * it_nom)
    best_len, best_span, cur = 0, (np.nan, np.nan), None
    for i, flag in enumerate(ok):
        if flag and cur is None:
            cur = i
        elif not flag and cur is not None:
            if (i - cur) > best_len:
                best_len = i - cur
                best_span = (float(vinp[cur]), float(vinp[i - 1]))
            cur = None
    if cur is not None and (len(ok) - cur) > best_len:
        best_span = (float(vinp[cur]), float(vinp[-1]))
    vmin, vmax = best_span
    return vmin, vmax, vmax - vmin


# ------------------------------------------------------------------
# 1. Load & Compute All Metrics Across 300 K / 77 K / 4.2 K
# ------------------------------------------------------------------
ac_curves = {}
icmr_curves = {}
noise_curves = {}
fix_ac_curves = {}
rows = []

for tag, label, t_phys, t_eff, color in TEMPS:
    op_ref = parse_op("phase5_analog/results/01_ota5t_ac_noise.log", label)
    op_fix = parse_op("phase5_analog/results/03_ota5t_bias_stress.log", label)

    ic_key = {"300k": "icore_300", "77k": "icore_77", "4k": "icore_4k"}[tag]
    icore = op_ref[ic_key]
    pcore_uW = VDD * icore * 1e6
    vbias = op_ref["v(vbias)"]
    itail = abs(op_ref["@m.xm5.msky130_fd_pr__nfet_01v8[id]"])
    id1 = abs(op_ref["@m.xm1.msky130_fd_pr__nfet_01v8[id]"])
    gm1 = op_ref["@m.xm1.msky130_fd_pr__nfet_01v8[gm]"]
    gm3 = op_ref["@m.xm3.msky130_fd_pr__pfet_01v8[gm]"]
    gm1_id1 = gm1 / id1

    freq, av_db, av_ph, av0_db, f_3db, ugbw, pm = parse_ac(f"phase5_analog/results/ota_ac_{tag}.txt")
    ac_curves[tag] = (freq, av_db, av_ph, av0_db, ugbw, pm)
    fom = (ugbw / 1e6) * (CL * 1e12) / (VDD * icore * 1e3)

    # ICMR
    di = np.loadtxt(f"phase5_analog/results/ota_icmr_{tag}.txt", skiprows=1)
    vinp, vout, it_icmr = di[:, 1], di[:, 2], di[:, 6]
    icmr_curves[tag] = (vinp, np.abs(vout - vinp) * 1e3, it_icmr * 1e6)
    i5_min, i5_max, i5_w = extract_icmr_bounds(vinp, vout, it_icmr, 5e-3)
    i20_min, i20_max, i20_w = extract_icmr_bounds(vinp, vout, it_icmr, 20e-3)

    # Fixed Vb stress
    ffix, dbfix, phfix, fix_av0, fix_f3db, fix_gbw, fix_pm = parse_ac(f"phase5_analog/results/ota_biasfix_ac_{tag}.txt")
    fix_ac_curves[tag] = (ffix, dbfix, fix_av0, fix_gbw)
    fix_itail = abs(op_fix["@m.xm5.msky130_fd_pr__nfet_01v8[id]"])

    # Noise
    nd = np.loadtxt(f"phase5_analog/results/ota_noise_{tag}.txt", skiprows=1)
    nf = nd[:, 0]
    vn_in = nd[:, 1]
    vn_out = nd[:, 2]
    pwr_cols = nd[:, 3:] ** 2
    p_1f_out = np.sum(pwr_cols[:, 1::3], axis=1)
    p_id_out = np.sum(pwr_cols[:, 2::3], axis=1)
    # Input-referred 1/f PSD (independent of CL roll-off)
    s_1f_in = p_1f_out * (vn_in ** 2) / np.maximum(vn_out ** 2, 1e-40)
    fc_sim = float(np.interp(0.0, np.log10((p_1f_out / np.maximum(p_id_out, 1e-40))[::-1]), nf[::-1]))
    m_int = (nf >= 10.0) & (nf <= 1e7)
    vn_rms_sim = float(np.sqrt(np.trapezoid(vn_in[m_int] ** 2, nf[m_int]))) * 1e6

    noise_curves[tag] = (nf, vn_in * 1e9, s_1f_in, fc_sim)

    # Analytical Pelgrom sigma_Vos ('t Hart et al. JEDS 2020)
    if tag == "300k":
        avtn, avtp, abn, abp = 6.5e-3, 4.6e-3, 0.010, 0.008
    elif tag == "4k":
        avtn, avtp, abn, abp = 9.7e-3, 6.8e-3, 0.031, 0.022
    else:
        avtn = np.nan

    if not np.isnan(avtn):
        sigma_vos_mv = float(np.sqrt(
            (avtn ** 2) / 5.0
            + ((gm3 / gm1) ** 2) * (avtp ** 2) / 8.0
            + ((id1 / gm1) ** 2) * ((abn ** 2) / 5.0 + (abp ** 2) / 8.0)
        ) * 1e3)
    else:
        sigma_vos_mv = np.nan

    rows.append({
        "Temp": label,
        "T_phys_K": t_phys,
        "T_eff_K": t_eff,
        "Itail_uA": round(itail * 1e6, 3),
        "P_core_uW": round(pcore_uW, 3),
        "Vbias_V": round(vbias, 4),
        "gm1_uS": round(gm1 * 1e6, 2),
        "gm1_Id1_invV": round(gm1_id1, 2),
        "gm3_uS": round(gm3 * 1e6, 2),
        "Av0_dB": round(av0_db, 2),
        "f_3dB_kHz": round(f_3db / 1e3, 2),
        "GBW_MHz": round(ugbw / 1e6, 2),
        "PM_deg": round(pm, 2),
        "FoM_MHz_pF_mW": round(fom, 1),
        "ICMR_5mV_min_V": round(i5_min, 3),
        "ICMR_5mV_max_V": round(i5_max, 3),
        "ICMR_5mV_width_V": round(i5_w, 3),
        "ICMR_20mV_min_V": round(i20_min, 3),
        "ICMR_20mV_max_V": round(i20_max, 3),
        "ICMR_20mV_width_V": round(i20_w, 3),
        "FixedVb_Itail_uA": round(fix_itail * 1e6, 5),
        "FixedVb_GBW_MHz": round(fix_gbw / 1e6, 4),
        "FixedVb_Av0_dB": round(fix_av0, 2),
        "vn_10Hz_nV_rtHz": round(float(np.interp(10.0, nf, vn_in)) * 1e9, 2),
        "vn_1kHz_nV_rtHz": round(float(np.interp(1e3, nf, vn_in)) * 1e9, 2),
        "vn_100kHz_nV_rtHz": round(float(np.interp(1e5, nf, vn_in)) * 1e9, 2),
        "vn_100MHz_nV_rtHz": round(float(np.interp(1e8, nf, vn_in)) * 1e9, 2),
        "fc_sim_MHz": round(fc_sim / 1e6, 2),
        "vn_rms_sim_uV": round(vn_rms_sim, 2),
        "sigma_Vos_mV": round(sigma_vos_mv, 3) if not np.isnan(sigma_vos_mv) else "",
    })

# ------------------------------------------------------------------
# 2. Analytical 4.2 K Overlays (Ohmori + Kiene) & Populate CSV
# ------------------------------------------------------------------
r4 = rows[2]
itail_4k = r4["Itail_uA"] * 1e-6
gm1_4k = r4["gm1_uS"] * 1e-6
gm3_4k = r4["gm3_uS"] * 1e-6

# Naive 4.2 K thermal limit (gamma=2/3 at T=4.2K; also check gamma=1.0 for sensitivity)
vn_therm_naive_g23 = float(np.sqrt(8 * KB * 4.2 * (2.0 / 3.0) * (1.0 + gm3_4k / gm1_4k) / gm1_4k)) * 1e9
vn_therm_naive_g10 = float(np.sqrt(8 * KB * 4.2 * 1.0 * (1.0 + gm3_4k / gm1_4k) / gm1_4k)) * 1e9
vn_shot_029 = float(np.sqrt(4.0 * Q_E * itail_4k * 0.29) / gm1_4k) * 1e9
vn_shot_050 = float(np.sqrt(4.0 * Q_E * itail_4k * 0.50) / gm1_4k) * 1e9
vn_shot_100 = float(np.sqrt(4.0 * Q_E * itail_4k * 1.00) / gm1_4k) * 1e9

# Hybrid 4.2 K PSD: S_1f_300k(f) + S_shot(F=0.29)
nf_300, _, s_1f_300k, _ = noise_curves["300k"]
s_shot_029 = (vn_shot_029 * 1e-9) ** 2
s_hybrid_4k = s_1f_300k + s_shot_029
vn_hybrid_4k_nv = np.sqrt(s_hybrid_4k) * 1e9

fc_hybrid_hz = float(np.interp(0.0, np.log10((s_1f_300k / s_shot_029)[::-1]), nf_300[::-1]))
m_int_h = (nf_300 >= 10.0) & (nf_300 <= 1e7)
vn_rms_hybrid_uV = float(np.sqrt(np.trapezoid(s_hybrid_4k[m_int_h], nf_300[m_int_h]))) * 1e6

for row in rows:
    if row["Temp"] == "4.2 K":
        row["vn_thermal_naive_4K_nV_rtHz"] = round(vn_therm_naive_g23, 3)
        row["vn_shot_F029_nV_rtHz"] = round(vn_shot_029, 2)
        row["vn_shot_F050_nV_rtHz"] = round(vn_shot_050, 2)
        row["fc_hybrid_MHz"] = round(fc_hybrid_hz / 1e6, 2)
        row["vn_rms_hybrid_uV"] = round(vn_rms_hybrid_uV, 2)
    else:
        row["vn_thermal_naive_4K_nV_rtHz"] = ""
        row["vn_shot_F029_nV_rtHz"] = ""
        row["vn_shot_F050_nV_rtHz"] = ""
        row["fc_hybrid_MHz"] = ""
        row["vn_rms_hybrid_uV"] = ""

csv_path = "phase5_analog/results/phase5_summary.csv"
fieldnames = list(rows[0].keys())
with open(csv_path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    w.writerows(rows)

print("=== OVERLAY A/B/C DIAGNOSTICS ===")
print(f"Naive 4.2 K thermal (gamma=2/3): {vn_therm_naive_g23:.3f} nV/rtHz | (gamma=1.0): {vn_therm_naive_g10:.3f} nV/rtHz")
print(f"Shot noise 4.2 K: F=0.29 -> {vn_shot_029:.2f} nV/rtHz | F=0.50 -> {vn_shot_050:.2f} nV/rtHz | F=1.0 -> {vn_shot_100:.2f} nV/rtHz")
print(f"Ratio shot(F=0.29..0.50) / naive(gamma=2/3): {vn_shot_029/vn_therm_naive_g23:.2f}x .. {vn_shot_050/vn_therm_naive_g23:.2f}x in V/rtHz ({(vn_shot_029/vn_therm_naive_g23)**2:.1f}x .. {(vn_shot_050/vn_therm_naive_g23)**2:.1f}x in PSD)")
print(f"Hybrid 4.2 K (Kiene 300K 1/f + Ohmori F=0.29 shot): fc_hybrid = {fc_hybrid_hz/1e6:.2f} MHz | Int RMS (10Hz-10MHz) = {vn_rms_hybrid_uV:.2f} uVrms (vs BSIM4 sim {rows[2]['vn_rms_sim_uV']:.2f} uVrms)")
print(f"Pelgrom sigma_Vos ('t Hart '20): 300 K = {rows[0]['sigma_Vos_mV']:.3f} mV (3sig={3*rows[0]['sigma_Vos_mV']:.2f} mV) -> 4.2 K = {rows[2]['sigma_Vos_mV']:.3f} mV (3sig={3*rows[2]['sigma_Vos_mV']:.2f} mV) [{(rows[2]['sigma_Vos_mV']/rows[0]['sigma_Vos_mV']-1)*100:+.1f}%]")
print(f"Saved {csv_path}")

# ------------------------------------------------------------------
# 3. Plot 1: fig5_1_bode_icmr.png (2-panel)
# ------------------------------------------------------------------
plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.alpha": 0.3})
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.0))

ax1_ph = ax1.twinx()
ax1_ph.grid(False)
for tag, label, _, _, col in TEMPS:
    f, av_db, av_ph, av0, gbw, pm = ac_curves[tag]
    ax1.semilogx(f, av_db, color=col, lw=2.0, label=f"{label}: Av0={av0:.1f} dB, GBW={gbw/1e6:.1f} MHz, PM={pm:.1f}°")
    ax1_ph.semilogx(f, av_ph, color=col, lw=1.2, ls="--", alpha=0.75)
    ax1.plot(gbw, 0.0, "o", color=col, ms=6)
ax1.axhline(0.0, color="k", lw=0.8, ls=":")
ax1.set(title="(a) 5T-OTA Open-Loop Bode Response (CL = 500 fF)", xlabel="Frequency (Hz)", ylabel="Magnitude |Av| (dB)", xlim=(1e2, 2e9), ylim=(-25, 46))
ax1_ph.set(ylabel="Phase (deg)", ylim=(-160, 10))
ax1.legend(loc="lower left", fontsize=8.3, framealpha=0.92)

ax2_it = ax2.twinx()
ax2_it.grid(False)
for tag, label, _, _, col in TEMPS:
    vinp, err_mv, it_ua = icmr_curves[tag]
    m = (vinp >= 0.60) & (vinp <= 1.65)
    ax2.semilogy(vinp[m], np.maximum(err_mv[m], 0.1), color=col, lw=2.0, label=f"{label} |Vout - Vin|")
    ax2_it.plot(vinp[m], it_ua[m], color=col, lw=1.3, ls=":", alpha=0.8)
ax2.axhline(5.0, color="#444", lw=1.0, ls="--", label="5 mV precision gate")
ax2.axhline(20.0, color="#888", lw=1.0, ls="-.", label="20 mV M4-triode gate")
ax2.axvline(0.800, color="#d62728", lw=0.9, ls=":", alpha=0.8)
ax2.axvline(0.850, color="#1f77b4", lw=0.9, ls=":", alpha=0.8)
ax2.annotate("Vcm,min +50 mV\n(0.800 -> 0.850 V)", xy=(0.850, 5.0), xytext=(0.62, 38),
             arrowprops=dict(arrowstyle="->", color="#1f77b4", lw=1.1), fontsize=8.5, color="#1f77b4", fontweight="bold")
ax2.annotate("M4 triode\n(~1.46 V)", xy=(1.46, 20.0), xytext=(1.28, 70),
             arrowprops=dict(arrowstyle="->", color="#555", lw=1.0), fontsize=8.5, color="#333")
ax2.set(title="(b) Unity-Gain ICMR Squeeze & Tail Current", xlabel="Input Common-Mode Voltage Vcm (V)", ylabel="|Vout - Vinp| Tracking Error (mV)", xlim=(0.60, 1.65), ylim=(0.3, 300))
ax2_it.set(ylabel="Itail (uA) [dotted]", ylim=(0, 48))
ax2.legend(loc="lower right", fontsize=8.0, framealpha=0.92)

plt.tight_layout()
plt.savefig("phase5_analog/results/fig5_1_bode_icmr.png", dpi=300)
plt.close(fig)

# ------------------------------------------------------------------
# 4. Plot 2: fig5_2_bias_stress.png (2-panel)
# ------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.0))

x = np.arange(len(TEMPS))
w = 0.34
it_ref = [r["Itail_uA"] for r in rows]
it_fix = [r["FixedVb_Itail_uA"] for r in rows]
gbw_ref = [r["GBW_MHz"] for r in rows]
gbw_fix = [r["FixedVb_GBW_MHz"] for r in rows]

ax1.bar(x - w / 2, it_ref, width=w, color="#1f77b4", alpha=0.85, label="Const-Iref Itail (uA)")
ax1.bar(x + w / 2, it_fix, width=w, color="#d62728", alpha=0.85, label="Fixed-Vb=0.6954V Itail (uA)")
ax1.plot(x - w / 2, gbw_ref, "ko-", lw=1.6, ms=6, label="Const-Iref GBW (MHz)")
ax1.plot(x + w / 2, gbw_fix, "s--", color="#ff7f0e", lw=1.6, ms=6, label="Fixed-Vb GBW (MHz)")
ax1.set_yscale("log")
ax1.set_xticks(x)
ax1.set_xticklabels(["300 K", "77 K", "4.2 K"])
ax1.set(title="(a) Cryo Freeze-Out: Constant-Iref vs. Fixed RT Vbias", ylabel="Itail (uA) / GBW (MHz) [log scale]", ylim=(1e-2, 3000))
ax1.annotate("Itail: 779x drop\n(38.1 uA -> 48.9 nA)", xy=(2 + w/2, 0.0489), xytext=(0.95, 0.06),
             arrowprops=dict(arrowstyle="->", color="#d62728", lw=1.2), fontsize=8.5, color="#d62728", fontweight="bold")
ax1.annotate("GBW: 311x slower\n(217.5 -> 0.70 MHz)", xy=(2 + w/2, 0.699), xytext=(1.05, 1.3),
             arrowprops=dict(arrowstyle="->", color="#cc5500", lw=1.2), fontsize=8.5, color="#cc5500", fontweight="bold")
ax1.legend(loc="upper left", fontsize=8.0, ncol=2, framealpha=0.92)

for tag, label, _, _, col in TEMPS:
    f1, db1, _, _, _, _ = ac_curves[tag]
    f2, db2, _, _ = fix_ac_curves[tag]
    ax2.semilogx(f1, db1, color=col, lw=2.0, label=f"{label} Const-Iref")
    ax2.semilogx(f2, db2, color=col, lw=1.8, ls="--", alpha=0.85, label=f"{label} Fixed-Vb")
ax2.axhline(0.0, color="k", lw=0.8, ls=":")
ax2.set(title="(b) Open-Loop Gain Collapse Under Fixed RT Bias", xlabel="Frequency (Hz)", ylabel="Magnitude |Av| (dB)", xlim=(1e2, 2e9), ylim=(-20, 45))
ax2.legend(loc="lower left", fontsize=8.0, ncol=2, framealpha=0.92)

plt.tight_layout()
plt.savefig("phase5_analog/results/fig5_2_bias_stress.png", dpi=300)
plt.close(fig)

# ------------------------------------------------------------------
# 5. Plot 3: fig5_3_noise_psd_overlays.png (wide log-log)
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 5.4))

# Shaded regions first
ax.axvspan(100, 5e4, color="#ffd700", alpha=0.16, label="Kiene '24: Lorentzian / RTN band (100 Hz – 50 kHz)")
ax.axhspan(vn_shot_029, vn_shot_050, color="#9467bd", alpha=0.18, label=f"Ohmori '23: 4.2 K shot-noise band (F=0.29–0.50: {vn_shot_029:.2f}–{vn_shot_050:.2f} nV/rtHz)")

for tag, label, _, _, col in TEMPS:
    nf, vn_nv, _, fc = noise_curves[tag]
    ax.loglog(nf, vn_nv, color=col, lw=2.2, label=f"BSIM4 Sim {label} (fc = {fc/1e6:.2f} MHz)")
    vn_at_fc = float(np.interp(fc, nf, vn_nv))
    ax.plot(fc, vn_at_fc, "o", color=col, ms=7, mec="k", mew=0.8, zorder=6)

ax.axhline(vn_therm_naive_g23, color="#2b8cbe", lw=1.6, ls="-.", label=f"Naive 4.2 K thermal limit (T=4.2K, gamma=2/3: {vn_therm_naive_g23:.2f} nV/rtHz)")
ax.loglog(nf_300, vn_hybrid_4k_nv, color="k", lw=2.0, ls=":", label=f"Hybrid 4.2 K (300 K 1/f + F=0.29 shot: fc={fc_hybrid_hz/1e6:.1f} MHz)")

ax.annotate(f"fc shifts 8.6x up\n(4.30 -> 37.06 MHz)", xy=(37.06e6, float(np.interp(37.06e6, noise_curves['4k'][0], noise_curves['4k'][1]))),
            xytext=(3.0e6, 95), arrowprops=dict(arrowstyle="->", color="#1f77b4", lw=1.2), fontsize=9, color="#1f77b4", fontweight="bold")
ax.annotate("BSIM4 T_eff=40.2 K\nlands near shot band\ncoincidentally!", xy=(3e8, 4.8), xytext=(1.5e7, 1.45),
            arrowprops=dict(arrowstyle="->", color="#6a3d9a", lw=1.1), fontsize=8.5, color="#6a3d9a")

ax.set(
    title="SKY130 5T-OTA Input-Referred Noise PSD: BSIM4 vs. Cryogenic Physics Overlays",
    xlabel="Frequency (Hz)",
    ylabel=r"Input-Referred Noise $v_{n,\mathrm{in}}$ (nV/$\sqrt{\mathrm{Hz}}$)",
    xlim=(1, 1e9),
    ylim=(0.5, 2e4),
)
ax.legend(loc="lower left", fontsize=8.2, framealpha=0.94)
plt.tight_layout()
plt.savefig("phase5_analog/results/fig5_3_noise_psd_overlays.png", dpi=300)
plt.close(fig)
print("Saved fig5_1_bode_icmr.png, fig5_2_bias_stress.png, fig5_3_noise_psd_overlays.png")
