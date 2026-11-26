# Cryogenic CMOS (300 K → 77 K → 4.2 K): SKY130 BSIM4 + 16 nm FinFET BSIM-CMG Study

An end-to-end open-source cryogenic CMOS characterization, circuit design, physical layout, noise/mismatch physics, and compact-modeling study spanning **130 nm Planar Bulk (SKY130 / BSIM4)** and **16 nm Tri-Gate FinFET (OSDI BSIM-CMG)** using batch `ngspice-47`, Magic VLSI, Netgen, KLayout, and Python inside Docker (`hpretl/iic-osic-tools`).

---

## Master Results Summary (300 K → 77 K → 4.2 K)

| Phase & Benchmark | Metric | 300 K | 77 K | 4.2 K | Cryo Delta / Key Takeaway |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Phase 2:** SKY130 `L=0.15u` NMOS | `Vth_CC` / `SS` / `gm_sat` | `0.693 V` / `86.8 mV/d` / `533.8 uS` | `0.797 V` / `40.7 mV/d` / `686.4 uS` | `0.850 V` / `23.1 mV/d` / `722.2 uS` | `+157 mV` `ΔVth`; `SS` saturates (`n=27.7`); `gm` `+35%` |
| **Phase 2:** SKY130 `L=0.15u` PMOS | `Vth_CC` / `SS` / `gm_sat` | `0.761 V` / `95.0 mV/d` / `240.1 uS` | `0.914 V` / `47.0 mV/d` / `374.7 uS` | `0.967 V` / `21.2 mV/d` / `394.9 uS` | `+206 mV` `ΔVth`; `SS` saturates (`n=25.4`); `gm` `+64%` |
| **Phase 3:** Pre-Layout Inverter (`CL=10 fF`) | `tpd` / `NM_L` / `NM_H` / `I_leak,avg` | `32.95 ps` / `0.672 V` / `0.754 V` / `315.2 pA` | `25.02 ps` / `0.729 V` / `0.821 V` / `1.36 pA` | `24.10 ps` / `0.779 V` / `0.836 V` / `1.36 pA` | `-26.9%` delay; `232×` leakage floor by 77 K |
| **Phase 3:** 5-Stage Ring Osc (`1.8 V`) | `f_osc` / `tpd/stg` / `P_avg` | `1.731 GHz` / `57.77 ps` / `438.0 uW` | `2.947 GHz` / `33.94 ps` / `728.0 uW` | `3.092 GHz` / `32.34 ps` / `757.6 uW` | `+78.6%` speed at `+73.0%` dynamic power |
| **Phase 4:** PEX Inverter (`DRC=0, LVS OK`) | `tpd` (PEX overhead) | `36.85 ps` (`+11.8%`) | `28.08 ps` (`+12.2%`) | `27.09 ps` (`+12.4%`) | `-26.5%` cryo speedup preserved post-layout |
| **Phase 5:** 5T-OTA (`Const-Iref=40 uA`) | `Av0` / `GBW` / `PM` / `FoM` | `36.94 dB` / `95.70 MHz` / `83.4°` / `697` | `39.31 dB` / `173.90 MHz` / `82.2°` / `1310` | `40.11 dB` / `217.46 MHz` / `81.8°` / `1686` | `2.42×` `FoM` (`MHz·pF/mW`) at `64.5 uW` |
| **Phase 5:** 5T-OTA ICMR & Fixed RT Bias | `ICMR (5mV/20mV)` / `Fixed-Vb Itail` | `0.275 V` / `0.655 V` / `38.12 uA` | `0.270 V` / `0.640 V` / `6.50 uA` | `0.250 V` / `0.615 V` / `48.91 nA` | `-9.1%` / `-6.1%` ICMR; **`779×` current crash** (`311×` GBW loss) |
| **Phase 5:** OTA Noise & Pelgrom Offset | `vn(100MHz)` / `fc` / `σ_Vos` | `16.89 nV/√Hz` / `4.30 MHz` / `3.16 mV` | `7.31 nV/√Hz` / `16.57 MHz` / `—` | `4.79 nV/√Hz` / `37.06 MHz` / `4.70 mV` | Hybrid 4.2 K `fc=186.9 MHz`; `σ_Vos` `+48.7%` |
| **Phase 6:** 16 nm FinFET Inv (`0.8 V, OSDI`) | `tpd` / `NM_L` / `NM_H` / `I_leak,avg` | `5.27 ps` / `41.0%` / `36.4%` / `344.5 pA` | `—` | `5.36 ps` / `47.5%` / `45.4%` / `0.0109 pA` | `31,600×` leakage drop; demonstrates `VSAT(T)` need |

---

## Visual Highlights

| OTA AC & ICMR (`fig5_1_bode_icmr.png`) | OTA Noise & Physics Overlays (`fig5_3_noise_psd_overlays.png`) |
| :---: | :---: |
| ![5T-OTA Bode & ICMR](phase5_analog/results/fig5_1_bode_icmr.png) | ![5T-OTA Noise Overlays](phase5_analog/results/fig5_3_noise_psd_overlays.png) |

| 5T-OTA Magic/KLayout Physical Layout (`DRC=0, LVS Match`) | SKY130 130 nm vs. 16 nm FinFET OSDI VTC |
| :---: | :---: |
| ![5T-OTA KLayout](phase5_analog/layout/ota5t_cryo_klayout.png) | ![Planar vs FinFET VTC](phase6_finfet/results/fig6_1_planar_vs_finfet_vtc.png) |

*(Additional figures: [baseline_300k.png](baseline_300k.png), [phase2_idvg_cryo.png](phase2_idvg_cryo.png), [phase2_lit_overlay.png](phase2_lit_overlay.png), [phase3_inverter.png](phase3_inverter.png), [phase3_ring_osc.png](phase3_ring_osc.png), [inv_cryo_klayout.png](phase4_layout/inv_cryo_klayout.png), and [fig5_2_bias_stress.png](phase5_analog/results/fig5_2_bias_stress.png).)*

---

## Repository Structure

```text
cryo_mos/
├── docs/
│   ├── Cryo_CMOS_Report.md            # Full 4-page technical report (Phases 0–6)
│   ├── Cryo_CMOS_Report.pdf           # PDF export of the technical report
│   └── literature_context.md          # Verified 11-paper reference corpus
├── baseline_300k.spice / cryo_sweep.spice / phase3_digital.spice
├── extract_cryo.ipynb / plot_baseline.ipynb / plot_phase3.ipynb
├── phase4_layout/                     # SKY130 inverter Magic/GDS, LVS, PEX & KLayout render
├── phase5_analog/
│   ├── netlists/                      # .spiceinit, 00_bin_check_0p5u, 01_ac_noise, 02_icmr, 03_bias_stress
│   ├── scripts/                       # calibrate_0p5u.py, analyze_phase5.py, run_phase5.sh
│   ├── layout/                        # 5T-OTA Magic/GDS (DRC=0, LVS matched), PEX & KLayout PNG
│   └── results/                       # phase5_summary.csv & fig5_1..3 PNGs
└── phase6_finfet/                     # 16 nm BSIM-CMG OSDI FinFET inverter, CSV & VTC plot
```

---

## Key Modeling Findings & Limitations

1. **BSIM4 Binning & Per-Instance Overrides:** SKY130's `L = 0.5u` analog devices resolve to `model.32` (NMOS) and `model.23` (PMOS), which carry distinct `vth0`, `kt1`, `ute`, and binned `l/w/p` temperature sub-terms (`lute, wute, pute, lkt1, wkt1, pkt1, kt2...`) plus per-instance subcircuit model copies. All 13 temperature terms must be zeroed per instance (`foreach inst ...`), and `delvto` must be recalibrated per `(W, L)` bin (`+0.0587 / +0.0968` NMOS, `-0.1126 / -0.1638` PMOS for `L=0.5u`).
2. **Container Init Trap:** In `hpretl/iic-osic-tools`, `SPICE_USERINIT_DIR` defaults to `ihp-sg13g2`. Always set `SPICE_USERINIT_DIR` to `phase5_analog/netlists` (which enables `ngbehavior=hsa` + `enable_noisy_r`) and use `.options sparse` for `.noise` (KLU does not support `.noise` in `ngspice-47`).
3. **Stock Noise & Mismatch Blind Spots:** Using `T_eff = 40.2 K` causes BSIM4 thermal noise (`4.79 nV/√Hz` @ 100 MHz) to land inside the `[Ohmori2023]` 4.2 K shot-noise band (`3.44–4.52 nV/√Hz`) coincidentally for the wrong physical reason, while naive 4.2 K thermal scaling (`0.846 nV/√Hz`) underestimates it by `4.1–5.3×`. Meanwhile, `[Kiene2024]` temperature-invariant `1/f` + Lorentzian features push realistic `fc_hybrid` to `186.93 MHz` (`85.81 uVrms`), and `[Hart2020]` Pelgrom mismatch predicts `+48.7%` higher OTA offset (`3.16 → 4.70 mV`).
4. **FinFET Velocity Saturation:** Boosting `U0` (`4× / 1.8×`) in `bsimcmg.osdi` without `[Pahwa2021]` cubic `VSAT(T)` scaling leaves 16 nm inverter delay flat (`5.27 → 5.36 ps`) despite `+120 mV` `ΔVT`.

---

## Docker Quickstart (`hpretl/iic-osic-tools`)

```bash
# Run full Phase 5 (bin check, 5T-OTA OP/AC/Noise, ICMR, bias-stress, overlays & plots)
docker run --rm -v "$(pwd):/foss/designs/cryo_mos" -w /foss/designs/cryo_mos hpretl/iic-osic-tools \
  --skip bash phase5_analog/scripts/run_phase5.sh

# Rebuild Phase 5 5T-OTA layout (Magic DRC=0 + Netgen LVS + PEX + KLayout PNG)
docker run --rm -v "$(pwd):/foss/designs/cryo_mos" -w /foss/designs/cryo_mos/phase5_analog/layout \
  hpretl/iic-osic-tools --skip bash build_ota5t.sh

# Run Phase 6 16 nm BSIM-CMG OSDI FinFET comparison
docker run --rm -v "$(pwd):/foss/designs/cryo_mos" -w /foss/designs/cryo_mos \
  hpretl/iic-osic-tools --skip bash -c \
  "cd phase6_finfet/netlists && ngspice -b finfet_inv_baseline.spice -o ../results/finfet_inv_baseline.log && cd /foss/designs/cryo_mos && python3 phase6_finfet/scripts/analyze_finfet.py"
```

---

## References

Full verified bibliography in [docs/literature_context.md](docs/literature_context.md) and detailed analysis in [docs/Cryo_CMOS_Report.md](docs/Cryo_CMOS_Report.md).
