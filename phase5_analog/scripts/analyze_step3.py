import re
import numpy as np

CL = 500e-15
VDD = 1.8

print("=== 1. ICMR SUMMARY (300 K / 77 K / 4.2 K) ===")
print(f"{'Temp':>6} | {'Vcm_min(V)':>10} | {'Vcm_max(V)':>10} | {'ICMR(V)':>8} | {'vs 300K':>8} | {'Err@0.9V(mV)':>12} | {'Itail@0.9V(uA)':>14}")
print("-" * 82)

icmr_300 = None
for tag, label in [("300k", "300 K"), ("77k", "77 K"), ("4k", "4.2 K")]:
    d = np.loadtxt(f"phase5_analog/results/ota_icmr_{tag}.txt", skiprows=1)
    # cols: scale, v(vinp), v(vout), v(vd1), v(vtail), v(vbias), itail
    vinp, vout, vd1, vtail, vbias, itail = d[:,1], d[:,2], d[:,3], d[:,4], d[:,5], d[:,6]
    err = np.abs(vout - vinp)
    # Nominal Itail at Vcm = 1.15 V
    itail_nom = float(np.interp(1.15, vinp, itail))
    valid = (err <= 5e-3) & (np.abs(itail - itail_nom) <= 0.15 * itail_nom)

    # Longest contiguous True run
    best_len = 0
    best_span = (np.nan, np.nan)
    cur_start = None
    for i, ok in enumerate(valid):
        if ok and cur_start is None:
            cur_start = i
        elif not ok and cur_start is not None:
            if (i - cur_start) > best_len:
                best_len = i - cur_start
                best_span = (vinp[cur_start], vinp[i - 1])
            cur_start = None
    if cur_start is not None and (len(valid) - cur_start) > best_len:
        best_span = (vinp[cur_start], vinp[-1])

    vmin, vmax = best_span
    width = vmax - vmin
    if icmr_300 is None:
        icmr_300 = width
        pct_str = "   base"
    else:
        pct_str = f"{(width - icmr_300)/icmr_300*100:+6.1f}%"

    err_09 = float(np.interp(0.90, vinp, err)) * 1e3
    it_09 = float(np.interp(0.90, vinp, itail)) * 1e6
    print(f"{label:>6} | {vmin:10.3f} | {vmax:10.3f} | {width:8.3f} | {pct_str:>8} | {err_09:12.2f} | {it_09:14.2f}")

print("\n=== 2. BIAS-STRESS COMPARISON (Constant-Iref vs Fixed Vb=0.6954V) ===")
log_ref = open("phase5_analog/results/01_ota5t_ac_noise.log").read()
log_fix = open("phase5_analog/results/03_ota5t_bias_stress.log").read()

def parse_op(log_txt, label):
    pat = rf"=== \[{re.escape(label)}\] OP NODES & CORE CURRENT ===(.*?)(?==== \[(?!{re.escape(label)}\] DEVICE)|\Z)"
    m = re.search(pat, log_txt, re.S)
    vals = {}
    for k, v in re.findall(r"([a-zA-Z0-9_.\[\]@()]+)\s*=\s*([+-]?[0-9.eE+-]+)", m.group(1)):
        vals[k] = float(v)
    return vals

def parse_ac(path):
    ac = np.loadtxt(path, skiprows=1)
    freq, av_mag, av_db, av_ph = ac[:,0], ac[:,1], ac[:,2], ac[:,3]
    av0_db = float(np.max(av_db))
    idx_pk = int(np.argmax(av_db))
    # find -3 dB rolloff after peak (handles low-freq Lfb rolloff if rout is huge!)
    post_db = av_db[idx_pk:]
    post_f = freq[idx_pk:]
    if np.min(post_db) <= av0_db - 3.0103:
        f_3db = float(np.interp(av0_db - 3.0103, post_db[::-1], post_f[::-1]))
    else:
        f_3db = np.nan
    if av0_db > 0.0 and np.min(post_db) <= 0.0:
        ugbw = float(np.interp(0.0, post_db[::-1], post_f[::-1]))
        ph_u = float(np.interp(ugbw, freq, av_ph))
        pm = 180.0 + ph_u
    else:
        ugbw = np.nan
        pm = np.nan
    return av0_db, f_3db, ugbw, pm, float(av_db[0])

def fmt_curr(a):
    return f"{a*1e6:7.2f} uA" if a >= 1e-6 else (f"{a*1e9:7.2f} nA" if a >= 1e-9 else f"{a*1e12:7.2f} pA")

def fmt_pwr(w):
    return f"{w*1e6:7.2f} uW" if w >= 1e-6 else (f"{w*1e9:7.2f} nW" if w >= 1e-9 else f"{w*1e12:7.2f} pW")

def fmt_freq(f):
    if np.isnan(f): return "   <0 dB"
    if f >= 1e6: return f"{f/1e6:6.2f} MHz"
    if f >= 1e3: return f"{f/1e3:6.2f} kHz"
    return f"{f:7.2f} Hz"

print(f"{'Mode':>13} | {'Temp':>5} | {'Itail':>10} | {'Pcore':>10} | {'gm1':>10} | {'Av0(dB)':>7} | {'f_3dB':>10} | {'GBW':>10} | {'PM(deg)':>7}")
print("-" * 102)
for tag, label in [("300k", "300 K"), ("77k", "77 K"), ("4k", "4.2 K")]:
    for mode, log_txt, ac_path in [
        ("Const-Iref", log_ref, f"phase5_analog/results/ota_ac_{tag}.txt"),
        ("Fixed-Vb",   log_fix, f"phase5_analog/results/ota_biasfix_ac_{tag}.txt"),
    ]:
        vals = parse_op(log_txt, label)
        itail = abs(vals["@m.xm5.msky130_fd_pr__nfet_01v8[id]"])
        ic_key = {"300k": "icore_300", "77k": "icore_77", "4k": "icore_4k"}[tag]
        pcore = VDD * vals[ic_key]
        gm1 = vals["@m.xm1.msky130_fd_pr__nfet_01v8[gm]"]
        gm_str = f"{gm1*1e6:6.1f} uS" if gm1 >= 1e-6 else f"{gm1*1e9:6.2f} nS"
        av0, f3db, gbw, pm, av_1hz = parse_ac(ac_path)
        pm_str = f"{pm:7.2f}" if not np.isnan(pm) else "    n/a"
        print(f"{mode:>13} | {label:>5} | {fmt_curr(itail):>10} | {fmt_pwr(pcore):>10} | {gm_str:>10} | {av0:7.2f} | {fmt_freq(f3db):>10} | {fmt_freq(gbw):>10} | {pm_str}")
