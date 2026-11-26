import re
import numpy as np

KB = 1.380649e-23
CL = 500e-15
VDD = 1.8

log_txt = open("phase5_analog/results/01_ota5t_ac_noise.log").read()

temps = [
    ("300k", "300 K", 300.0, 300.0),
    ("77k",  "77 K",  77.0,  86.8),
    ("4k",   "4.2 K", 4.2,   40.2),
]

def parse_log_op(tag_label):
    pat = rf"=== \[{re.escape(tag_label)}\] OP NODES & CORE CURRENT ===(.*?)(?==== \[(?!{re.escape(tag_label)}\] DEVICE)|\Z)"
    m = re.search(pat, log_txt, re.S)
    block = m.group(1) if m else ""
    vals = {}
    for k, v in re.findall(r"([a-zA-Z0-9_.\[\]@()]+)\s*=\s*([+-]?[0-9.eE+-]+)", block):
        vals[k] = float(v)
    return vals

print("=== 1. BIN & SATURATION CHECK ===")
op_data = {}
for tag, label, t_phys, t_eff in temps:
    vals = parse_log_op(label)
    op_data[tag] = vals
    icore = vals.get(f"icore_{tag.replace('k','')}", vals.get("icore_300", vals.get("icore_77", vals.get("icore_4k", np.nan))))
    # exact key lookup
    ic_key = {"300k": "icore_300", "77k": "icore_77", "4k": "icore_4k"}[tag]
    icore = vals[ic_key]
    print(f"\n[{label}] v(vout)={vals['v(vout)']:.4f} V | v(vd1)={vals['v(vd1)']:.4f} V | v(vtail)={vals['v(vtail)']:.4f} V | v(vbias)={vals['v(vbias)']:.4f} V | I_core={icore*1e6:.2f} uA")
    for idx, dev in [(1,"nfet"), (2,"nfet"), (3,"pfet"), (4,"pfet"), (5,"nfet"), (6,"nfet")]:
        p = f"@m.xm{idx}.msky130_fd_pr__{dev}_01v8"
        id_v = abs(vals[f"{p}[id]"])
        vgs = abs(vals[f"{p}[vgs]"])
        vth = abs(vals[f"{p}[vth]"])
        vds = abs(vals[f"{p}[vds]"])
        vdsat = abs(vals[f"{p}[vdsat]"])
        gm = vals[f"{p}[gm]"]
        gds = vals[f"{p}[gds]"]
        margin = vds - vdsat
        sat_ok = "SAT" if margin > 0 else "TRIODE/OFF"
        print(f"  M{idx} ({dev}): Id={id_v*1e6:6.2f}uA | |Vgs|={vgs:.3f} | |Vth|={vth:.3f} | |Vds|={vds:.3f} | |Vdsat|={vdsat:.3f} | margin={margin*1e3:+6.1f}mV [{sat_ok}] | gm={gm*1e6:6.1f}uS | gm/Id={gm/id_v:5.2f} | gds={gds*1e6:5.2f}uS")

print("\n=== 2. CORE PERFORMANCE TABLE ===")
print(f"{'Temp':>6} | {'Itail(uA)':>9} | {'Pcore(uW)':>9} | {'Vbias(V)':>8} | {'gm1(uS)':>8} | {'gm1/Id1':>7} | {'gm3(uS)':>8} | {'Av0(dB)':>7} | {'f_3dB(kHz)':>10} | {'GBW(MHz)':>8} | {'PM(deg)':>7} | {'FoM(MHz*pF/mW)':>14}")
print("-" * 130)
for tag, label, t_phys, t_eff in temps:
    vals = op_data[tag]
    ic_key = {"300k": "icore_300", "77k": "icore_77", "4k": "icore_4k"}[tag]
    icore = vals[ic_key]
    pcore = VDD * icore
    itail = abs(vals["@m.xm5.msky130_fd_pr__nfet_01v8[id]"])
    id1 = abs(vals["@m.xm1.msky130_fd_pr__nfet_01v8[id]"])
    gm1 = vals["@m.xm1.msky130_fd_pr__nfet_01v8[gm]"]
    gm3 = vals["@m.xm3.msky130_fd_pr__pfet_01v8[gm]"]
    vbias = vals["v(vbias)"]

    ac = np.loadtxt(f"phase5_analog/results/ota_ac_{tag}.txt", skiprows=1)
    freq, av_mag, av_db, av_ph = ac[:,0], ac[:,1], ac[:,2], ac[:,3]
    av0_db = av_db[0]
    f_3db = np.interp(av0_db - 3.0103, av_db[::-1], freq[::-1])
    # unity gain crossing
    ugbw = np.interp(0.0, av_db[::-1], freq[::-1])
    ph_at_ugbw = np.interp(ugbw, freq, av_ph)
    pm = 180.0 + ph_at_ugbw  # since phase starts near 0 deg and drops toward -90/-180
    fom = (ugbw / 1e6) * (CL * 1e12) / (pcore * 1e3)
    print(f"{label:>6} | {itail*1e6:9.2f} | {pcore*1e6:9.2f} | {vbias:8.4f} | {gm1*1e6:8.2f} | {gm1/id1:7.2f} | {gm3*1e6:8.2f} | {av0_db:7.2f} | {f_3db/1e3:10.2f} | {ugbw/1e6:8.2f} | {pm:7.2f} | {fom:14.1f}")

print("\n=== 3. NOISE SANITY CHECK & BREAKDOWN ===")
for tag, label, t_phys, t_eff in temps:
    vals = op_data[tag]
    gm1 = vals["@m.xm1.msky130_fd_pr__nfet_01v8[gm]"]
    gm3 = vals["@m.xm3.msky130_fd_pr__pfet_01v8[gm]"]
    nd = np.loadtxt(f"phase5_analog/results/ota_noise_{tag}.txt", skiprows=1)
    f = nd[:,0]
    inoise_raw = nd[:,1]
    onoise_raw = nd[:,2]

    # Compare 100 MHz & 1 GHz against analytical sqrt(2 * 4kT*gamma*(1+gm3/gm1)/gm1)
    idx_100m = np.argmin(np.abs(f - 1e8))
    idx_1g = np.argmin(np.abs(f - 1e9))
    vn_100m_as_v_rthz = inoise_raw[idx_100m]
    vn_100m_as_sqrt = np.sqrt(inoise_raw[idx_100m])
    anal_g23_teff = np.sqrt(2 * 4 * KB * t_eff * (2/3) * (1 + gm3/gm1) / gm1)
    anal_g10_teff = np.sqrt(2 * 4 * KB * t_eff * 1.0 * (1 + gm3/gm1) / gm1)
    print(f"\n[{label}] (T_eff={t_eff}K, T_phys={t_phys}K)")
    print(f"  100 MHz raw={inoise_raw[idx_100m]:.4e} | as V/rtHz={vn_100m_as_v_rthz*1e9:.3f} nV/rtHz | 1 GHz={inoise_raw[idx_1g]*1e9:.3f} nV/rtHz (if V/rtHz)")
    print(f"  Analytical (T_eff, gamma=2/3..1): {anal_g23_teff*1e9:.3f} .. {anal_g10_teff*1e9:.3f} nV/rtHz")

    # Determine unit: if inoise_raw is voltage-density (V/rtHz), ratio to anal_g23_teff ~ 1; else sqrt(raw) ~ 1
    if abs(np.log10(vn_100m_as_v_rthz / anal_g23_teff)) < abs(np.log10(vn_100m_as_sqrt / anal_g23_teff)):
        vn_in = inoise_raw
        vn_out = onoise_raw
        unit_mode = "V/rtHz (linear)"
        # per-device columns are also V/rtHz -> square to get PSD share
        pwr_cols = nd[:, 3:] ** 2
    else:
        vn_in = np.sqrt(inoise_raw)
        vn_out = np.sqrt(onoise_raw)
        unit_mode = "V^2/Hz (squared)"
        pwr_cols = nd[:, 3:]

    print(f"  Detected ngspice noise unit: {unit_mode}")
    spots = {}
    for fs in [10.0, 1e3, 1e5, 1e8, 1e9]:
        spots[fs] = float(np.interp(fs, f, vn_in))
    # True white thermal floor from 1 GHz (or pure id-noise sum scaled to input at 100 MHz)
    vn_white = spots[1e9]
    # 1/f corner: where total 1/f PSD == total id/thermal PSD (exact physical corner!)
    p_1f = np.sum(pwr_cols[:, 1::3], axis=1)
    p_id = np.sum(pwr_cols[:, 2::3], axis=1)
    ratio_1f_id = p_1f / np.maximum(p_id, 1e-40)
    fc_exact = float(np.interp(0.0, np.log10(ratio_1f_id[::-1]), f[::-1]))
    fc_sqrt2 = float(np.interp(np.sqrt(2)*vn_white, vn_in[::-1], f[::-1]))
    # Integrated RMS noise 10 Hz - 10 MHz
    m_int = (f >= 10.0) & (f <= 1e7)
    vrms = float(np.sqrt(np.trapezoid(vn_in[m_int]**2, f[m_int])))
    print(f"  Spots (nV/rtHz): 10Hz={spots[10.0]*1e9:.1f} | 1kHz={spots[1e3]*1e9:.2f} | 100kHz={spots[1e5]*1e9:.2f} | 100MHz={spots[1e8]*1e9:.2f} | 1GHz={spots[1e9]*1e9:.2f}")
    print(f"  1/f corner: fc(1/f==id) = {fc_exact/1e6:.2f} MHz | fc(sqrt(2)*1GHz) = {fc_sqrt2/1e6:.2f} MHz | Int RMS (10Hz-10MHz) = {vrms*1e6:.2f} uVrms")

    # Contributor breakdown at 1 kHz and 100 MHz
    # Columns 3..20: for each m1..m6: total, 1overf, id (3 cols each)
    for fchk, flabel in [(1e3, "1 kHz"), (1e8, "100 MHz")]:
        j = np.argmin(np.abs(f - fchk))
        tot_p = vn_out[j]**2
        shares = {}
        for k, mname in enumerate(["M1","M2","M3","M4","M5","M6"]):
            shares[mname] = (pwr_cols[j, 3*k]/tot_p*100, pwr_cols[j, 3*k+1]/tot_p*100, pwr_cols[j, 3*k+2]/tot_p*100)
        m12 = shares["M1"][0] + shares["M2"][0]
        m34 = shares["M3"][0] + shares["M4"][0]
        m56 = shares["M5"][0] + shares["M6"][0]
        print(f"  Contributors @ {flabel:>7}: M1+M2={m12:5.1f}% (1/f={shares['M1'][1]+shares['M2'][1]:4.1f}%, id={shares['M1'][2]+shares['M2'][2]:4.1f}%) | M3+M4={m34:5.1f}% (1/f={shares['M3'][1]+shares['M4'][1]:4.1f}%, id={shares['M3'][2]+shares['M4'][2]:4.1f}%) | M5+M6={m56:4.1f}%")
