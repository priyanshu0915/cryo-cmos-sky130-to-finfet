import subprocess
import numpy as np

PARAMS = [
    "ute", "lute", "wute", "pute",
    "kt1", "lkt1", "wkt1", "pkt1", "kt1l",
    "kt2", "lkt2", "wkt2", "pkt2",
]

def run_case(delv_n77, delv_p77, delv_n4, delv_p4, zero_extra_mob=False):
    extra = ["at", "lat", "wat", "pat", "ua1", "lua1", "wua1", "pua1", "ub1", "lub1", "wub1", "pub1", "uc1", "luc1", "wuc1", "puc1"] if zero_extra_mob else []
    alters = []
    for p in PARAMS + extra:
        alters.append(f"altermod @m.xmn.msky130_fd_pr__nfet_01v8[{p}] = 0")
        alters.append(f"altermod @m.xmp.msky130_fd_pr__pfet_01v8[{p}] = 0")
    alter_blk = "\n  ".join(alters)

    net = f"""* Calibration sweep L=0.5u
.lib /foss/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice tt
.options gmin=1e-16 abstol=1e-16

Vdn dn 0 0.9
Vgn gn 0 0.9
Xmn dn gn 0 0 sky130_fd_pr__nfet_01v8 L=0.5 W=10 nf=4
+ ad='int((nf+1)/2) * W/nf * 0.29' as='int((nf+2)/2) * W/nf * 0.29'
+ pd='2*int((nf+1)/2) * (W/nf + 0.29)' ps='2*int((nf+2)/2) * (W/nf + 0.29)'
+ nrd='0.29 / W' nrs='0.29 / W' sa=0 sb=0 sd=0 mult=1 m=1

Vdd vdd 0 1.8
Vdp dp 0 0.9
Vgp gp 0 0.9
Xmp dp gp vdd vdd sky130_fd_pr__pfet_01v8 L=0.5 W=16 nf=4
+ ad='int((nf+1)/2) * W/nf * 0.29' as='int((nf+2)/2) * W/nf * 0.29'
+ pd='2*int((nf+1)/2) * (W/nf + 0.29)' ps='2*int((nf+2)/2) * (W/nf + 0.29)'
+ nrd='0.29 / W' nrs='0.29 / W' sa=0 sb=0 sd=0 mult=1 m=1

.control
  set wr_vecnames
  set wr_singlescale

  option temp = 26.85
  op
  print @m.xmn.msky130_fd_pr__nfet_01v8[vth] @m.xmn.msky130_fd_pr__nfet_01v8[gm] @m.xmn.msky130_fd_pr__nfet_01v8[gds]
  print @m.xmp.msky130_fd_pr__pfet_01v8[vth] @m.xmp.msky130_fd_pr__pfet_01v8[gm] @m.xmp.msky130_fd_pr__pfet_01v8[gds]
  dc Vgn 0 1.8 0.005
  let idn = -i(Vdn)
  wrdata /tmp/cal_n_300k.txt idn
  dc Vgp 1.8 0 -0.005
  let idp = i(Vdp)
  wrdata /tmp/cal_p_300k.txt idp

  {alter_blk}

  option temp = -186.35
  alter @m.xmn.msky130_fd_pr__nfet_01v8[delvto] = {delv_n77}
  alter @m.xmn.msky130_fd_pr__nfet_01v8[mulu0]  = 1.65
  alter @m.xmp.msky130_fd_pr__pfet_01v8[delvto] = {delv_p77}
  alter @m.xmp.msky130_fd_pr__pfet_01v8[mulu0]  = 1.50
  op
  print @m.xmn.msky130_fd_pr__nfet_01v8[vth] @m.xmn.msky130_fd_pr__nfet_01v8[gm] @m.xmn.msky130_fd_pr__nfet_01v8[gds]
  print @m.xmp.msky130_fd_pr__pfet_01v8[vth] @m.xmp.msky130_fd_pr__pfet_01v8[gm] @m.xmp.msky130_fd_pr__pfet_01v8[gds]
  dc Vgn 0 1.8 0.005
  let idn = -i(Vdn)
  wrdata /tmp/cal_n_77k.txt idn
  dc Vgp 1.8 0 -0.005
  let idp = i(Vdp)
  wrdata /tmp/cal_p_77k.txt idp

  option temp = -232.95
  alter @m.xmn.msky130_fd_pr__nfet_01v8[delvto] = {delv_n4}
  alter @m.xmn.msky130_fd_pr__nfet_01v8[mulu0]  = 2.05
  alter @m.xmp.msky130_fd_pr__pfet_01v8[delvto] = {delv_p4}
  alter @m.xmp.msky130_fd_pr__pfet_01v8[mulu0]  = 1.80
  op
  print @m.xmn.msky130_fd_pr__nfet_01v8[vth] @m.xmn.msky130_fd_pr__nfet_01v8[gm] @m.xmn.msky130_fd_pr__nfet_01v8[gds]
  print @m.xmp.msky130_fd_pr__pfet_01v8[vth] @m.xmp.msky130_fd_pr__pfet_01v8[gm] @m.xmp.msky130_fd_pr__pfet_01v8[gds]
  dc Vgn 0 1.8 0.005
  let idn = -i(Vdn)
  wrdata /tmp/cal_n_4k.txt idn
  dc Vgp 1.8 0 -0.005
  let idp = i(Vdp)
  wrdata /tmp/cal_p_4k.txt idp
  quit
.endc
.end
"""
    open("/tmp/cal.spice", "w").write(net)
    out = subprocess.check_output(["ngspice", "-b", "/tmp/cal.spice"], text=True, stderr=subprocess.STDOUT)
    errs = [l for l in out.splitlines() if "Error" in l or "Warning" in l]
    if errs:
        print("ERRORS/WARNINGS:", errs[:10])
    res = {}
    for dev, w in [("n", 10.0), ("p", 16.0)]:
        v0 = g0 = None
        res[dev] = {}
        for t in ["300k", "77k", "4k"]:
            d = np.loadtxt(f"/tmp/cal_{dev}_{t}.txt", skiprows=1)
            vg, idd = d[:, 0], np.maximum(d[:, 1], 1e-18)
            if dev == "p":
                vg = 1.8 - vg
                idx = np.argsort(vg)
                vg, idd = vg[idx], idd[idx]
            ith = 1e-7 * (w / 0.5)
            vth_cc = float(np.interp(np.log10(ith), np.log10(idd), vg))
            gm_pk = float(np.max(np.gradient(idd, vg)))
            if v0 is None:
                v0, g0 = vth_cc, gm_pk
            res[dev][t] = (vth_cc, (vth_cc - v0) * 1e3, gm_pk, gm_pk / g0)
    return res, out

print("--- PASS 1: delvto=0, only ute/kt1/kt2 subterms zeroed ---")
r0, _ = run_case(0, 0, 0, 0, zero_extra_mob=False)
for dev in ["n", "p"]:
    for t, val in r0[dev].items():
        print(f"  {dev} {t:4s}: Vth_CC={val[0]:.4f}V (d={val[1]:+.1f}mV) | gm_pk={val[2]*1e3:.3f}mS ({val[3]:.2f}x)")

# Compute needed delvto from Pass 1:
# NMOS: +delvto shifts Vth up by +delvto
dn77 = round((105.0 - r0["n"]["77k"][1]) / 1e3, 4)
dn4  = round((157.0 - r0["n"]["4k"][1]) / 1e3, 4)
# PMOS: -delvto shifts |Vth| up by -delvto
dp77 = round(-(153.0 - r0["p"]["77k"][1]) / 1e3, 4)
dp4  = round(-(206.0 - r0["p"]["4k"][1]) / 1e3, 4)
print(f"\nEstimated delvto: n77={dn77}, p77={dp77}, n4={dn4}, p4={dp4}")

print("\n--- PASS 2: Solved delvto, only ute/kt1/kt2 subterms zeroed ---")
r1, _ = run_case(dn77, dp77, dn4, dp4, zero_extra_mob=False)
for dev in ["n", "p"]:
    for t, val in r1[dev].items():
        print(f"  {dev} {t:4s}: Vth_CC={val[0]:.4f}V (d={val[1]:+.1f}mV) | gm_pk={val[2]*1e3:.3f}mS ({val[3]:.2f}x)")

print("\n--- PASS 3: Solved delvto + at/ua1/ub1/uc1 also zeroed ---")
r2, _ = run_case(0, 0, 0, 0, zero_extra_mob=True)
dn77b = round((105.0 - r2["n"]["77k"][1]) / 1e3, 4)
dn4b  = round((157.0 - r2["n"]["4k"][1]) / 1e3, 4)
dp77b = round(-(153.0 - r2["p"]["77k"][1]) / 1e3, 4)
dp4b  = round(-(206.0 - r2["p"]["4k"][1]) / 1e3, 4)
r3, _ = run_case(dn77b, dp77b, dn4b, dp4b, zero_extra_mob=True)
print(f"delvto(extra=0): n77={dn77b}, p77={dp77b}, n4={dn4b}, p4={dp4b}")
for dev in ["n", "p"]:
    for t, val in r3[dev].items():
        print(f"  {dev} {t:4s}: Vth_CC={val[0]:.4f}V (d={val[1]:+.1f}mV) | gm_pk={val[2]*1e3:.3f}mS ({val[3]:.2f}x)")
