# Cryogenic CMOS (300 K → 4.2 K) — SKY130 BSIM4 & 16 nm FinFET OSDI Study

> **End-to-end cryogenic CMOS device calibration, digital/PEX verification, `L = 0.5 um` 5T-OTA analog/noise/layout design, and 16 nm FinFET (`bsimcmg.osdi`) technology scaling analysis from 300 K down to 4.2 K.**

[![PDK: SKY130 130nm](https://img.shields.io/badge/PDK-SKY130%20130nm-blue)]()
[![Model: BSIM4 | BSIM-CMG OSDI](https://img.shields.io/badge/Models-BSIM4%20%7C%20BSIM--CMG%20OSDI-00979D)]()
[![EDA: ngspice-47 | Magic | Netgen | KLayout](https://img.shields.io/badge/EDA-ngspice--47%20%7C%20Magic%20%7C%20Netgen%20%7C%20KLayout-orange)]()
[![Temp Range: 300 K → 4.2 K](https://img.shields.io/badge/Temp-300K%20%E2%86%92%2077K%20%E2%86%92%204.2K-green)]()

---

## Table of Contents
1. [Overview](#overview)
2. [Methodology & Flow Architecture](#methodology--flow-architecture)
3. [Master Results Summary (Phases 2–6)](#master-results-summary-phases-26)
4. [Phase Breakdown & Key Findings](#phase-breakdown--key-findings)
5. [Visual Results Gallery](#visual-results-gallery)
6. [Key Modeling Pitfalls & Limitations](#key-modeling-pitfalls--limitations)
7. [Repository Structure](#repository-structure)
8. [Prerequisites & Quick Start](#prerequisites--quick-start)
9. [Citations](#citations)

---

## Overview

Fault-tolerant quantum processors require cryogenic control and readout ICs operating at the `4 K` stage to eliminate the room-temperature wiring bottleneck while staying within a strict **`~1 mW/qubit`** cooling budget `[Patra2018]`. Standard foundry PDKs are fitted around `300 K` (`-40 °C` to `125 °C`): extrapolating stock BSIM4 to `4.2 K` causes unphysical subthreshold slope (`SS`) collapse, runaway mobility, and wrong threshold shifts `[Incandela2018, Beckers2018]`.

This repository implements a complete, reproducible open-source cryogenic CMOS workflow inside `hpretl/iic-osic-tools`:
- **Phases 0–2:** Literature calibration of SKY130 (`130 nm` bulk CMOS) using effective temperature $T_{\text{eff}} = \sqrt{T^2 + T_0^2}$ ($T_0 = 40\text{ K}$) and disabled RT temperature-extrapolation terms.
- **Phases 3–4:** Pre-layout inverter & 5-stage ring oscillator benchmarking, followed by full-cell Magic VLSI layout (`DRC = 0`), Netgen LVS, and PEX post-layout delay verification.
- **Phase 5:** Analog `L = 0.5 um` bin recalibration (`model.32` / `model.23`), `5T-OTA` (`+ M6` tail mirror) AC/OP/ICMR/fixed-RT-bias stress simulations, DRC/LVS-clean physical layout, and analytical 4.2 K shot-noise `[Ohmori2023]`, $1/f$ hybrid `[Kiene2024]`, and Pelgrom mismatch `[Hart2020]` overlays.
- **Phase 6:** Exploratory `16 nm` FinFET inverter simulation using the container's precompiled `bsimcmg.osdi` (`bsimcmg_va`) and cross-technology comparison against commercial `16 nm` FinFET and `28 nm` FD-SOI literature `[Han2021, Pahwa2021, Catapano2024]`.

📄 **Full Technical Report:** [docs/Cryo_CMOS_Report.pdf](docs/Cryo_CMOS_Report.pdf) ([Markdown source](docs/Cryo_CMOS_Report.md) | [Verified 11-paper corpus](docs/literature_context.md))

---

## Methodology & Flow Architecture

```text
  ┌──────────────────────────────────────────────────────────────────────┐
  │ Phase 0–2: SKY130 BSIM4 Cryo Calibration (300 K / 77 K / 4.2 K)     │
  │  • T_eff = sqrt(T^2 + 40^2) -> 86.8 K (77 K), 40.2 K (4.2 K)         │
  │  • Zero RT temp terms + fit delvto / mulu0 per (W, L) bin            │
  └───────────────────────────────┬──────────────────────────────────────┘
                                  │
          ┌───────────────────────┴───────────────────────┐
          ▼                                               ▼
  ┌───────────────────────────┐           ┌──────────────────────────────┐
  │ Phase 3–4: Digital & PEX  │           │ Phase 5: Analog 5T-OTA (0.5u)│
  │  • Inverter + 5-stg RO    │           │  • Per-instance 13-term zero │
  │  • Magic inv_cryo (DRC=0) │           │  • AC/Noise, ICMR, Vb-stress │
  │  • Netgen LVS + PEX (-26%)│           │  • Magic ota5t_cryo (DRC=0)  │
  └───────────────────────────┘           │  • Shot/1/f/Pelgrom Overlays │
                                          └──────────────┬───────────────┘
                                                         │
                                                         ▼
                                          ┌──────────────────────────────┐
                                          │ Phase 6: 16 nm FinFET OSDI   │
                                          │  • bsimcmg_va (Vdd = 0.8 V)  │
                                          │  • Planar vs FinFET vs FDSOI │
                                          └──────────────────────────────┘
```

---

## Master Results Summary (Phases 2–6)

| Phase & Benchmark | Metric | 300 K | 77 K | 4.2 K | Cryo Delta / Key Takeaway |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Phase 2:** SKY130 `L=0.15u` NMOS | `Vth_CC` / `SS` / `gm_sat` | `0.693 V` / `86.8 mV/d` / `533.8 uS` | `0.797 V` / `40.7 mV/d` / `686.4 uS` | `0.850 V` / `23.1 mV/d` / `722.2 uS` | `+157 mV` `ΔVth`; `SS` saturates (`n=27.7`); `gm` `+35%` |
| **Phase 2:** SKY130 `L=0.15u` PMOS | `Vth_CC` / `SS` / `gm_sat` | `0.761 V` / `95.0 mV/d` / `240.1 uS` | `0.914 V` / `47.0 mV/d` / `374.7 uS` | `0.967 V` / `21.2 mV/d` / `394.9 uS` | `+206 mV` `ΔVth`; `SS` saturates (`n=25.4`); `gm` `+64%` |
| **Phase 3:** Pre-Layout Inv (`CL=10 fF`) | `tpd` / `NM_L` / `NM_H` / `I_leak,avg` | `32.95 ps` / `0.672 V` / `0.754 V` / `315.2 pA` | `25.02 ps` / `0.729 V` / `0.821 V` / `1.36 pA` | `24.10 ps` / `0.779 V` / `0.836 V` / `1.36 pA` | `-26.9%` delay; `232×` leakage floor by 77 K |
| **Phase 3:** 5-Stage Ring Osc (`1.8 V`) | `f_osc` / `tpd/stg` / `P_avg` | `1.731 GHz` / `57.77 ps` / `438.0 uW` | `2.947 GHz` / `33.94 ps` / `728.0 uW` | `3.092 GHz` / `32.34 ps` / `757.6 uW` | `+78.6%` speed at `+73.0%` dynamic power |
| **Phase 4:** PEX Inv (`DRC=0, LVS OK`) | `tpd` (PEX overhead) | `36.85 ps` (`+11.8%`) | `28.08 ps` (`+12.2%`) | `27.09 ps` (`+12.4%`) | `-26.5%` cryo speedup preserved post-layout |
| **Phase 5:** 5T-OTA (`Const-Iref=40 uA`) | `Av0` / `GBW` / `PM` / `FoM` | `36.94 dB` / `95.70 MHz` / `83.4°` / `697` | `39.31 dB` / `173.90 MHz` / `82.2°` / `1310` | `40.11 dB` / `217.46 MHz` / `81.8°` / `1686` | `2.42×` `FoM` (`MHz·pF/mW`) at `64.5 uW` |
| **Phase 5:** OTA ICMR & Fixed RT Bias | `ICMR (5mV/20mV)` / `Fixed-Vb Itail` | `0.275 V` / `0.655 V` / `38.12 uA` | `0.270 V` / `0.640 V` / `6.50 uA` | `0.250 V` / `0.615 V` / `48.91 nA` | `-9.1%` / `-6.1%` ICMR; **`779×` current crash** (`311×` GBW loss) |
| **Phase 5:** OTA Noise & Pelgrom Offset | `vn(100MHz)` / `fc` / `σ_Vos` | `16.89 nV/√Hz` / `4.30 MHz` / `3.16 mV` | `7.31 nV/√Hz` / `16.57 MHz` / `—` | `4.79 nV/√Hz` / `37.06 MHz` / `4.70 mV` | Hybrid 4.2 K `fc=186.9 MHz`; `σ_Vos` `+48.7%` |
| **Phase 6:** 16 nm FinFET Inv (`0.8 V, OSDI`) | `tpd` / `NM_L` / `NM_H` / `I_leak,avg` | `5.27 ps` / `41.0%` / `36.4%` / `344.5 pA` | `—` | `5.36 ps` / `47.5%` / `45.4%` / `0.0109 pA` | `31,600×` leakage drop; demonstrates `VSAT(T)` need |

---

## Phase Breakdown & Key Findings

- **Phases 1–4 (Device & Digital/PEX):** Using `T_eff` ($T_0 = 40\text{ K}$), SKY130 `SS` clamps at `23.1 mV/dec` (NMOS) and `21.2 mV/dec` (PMOS), matching bulk cryo band-tail saturation `[Bohuslavskyi2019, Beckers2018]`. Post-layout PEX delay drops `-26.5%` (`36.85 → 27.09 ps`), corroborating `[Patra2018]` (`-20%` on 160 nm bulk).
- **Phase 5 (5T-OTA Analog, Layout & Noise):** Sized across two bins (`M1/M2: 10/0.5 nf=4`, `M5/M6: 20/0.5 nf=8` on `model.32`; `M3/M4: 16/0.5 nf=4` on `model.23`, `CL = 500 fF`). All transistors remain in saturation (`> 253 mV` margin). Fixed `300 K` gate bias (`0.6954 V`) freezes out `M5` at `4.2 K`, collapsing `Itail` `779×` and degrading `GBW` `311×`. Physical layout (`ota5t_cryo.mag`) passed Magic `DRC = 0` and Netgen LVS uniquely.
- **Phase 5 (Analytical Physics Overlays):** Naive `4.2 K` thermal noise (`0.846 nV/√Hz`) underpredicts `[Ohmori2023]` shot noise (`3.44–4.52 nV/√Hz` for $F=0.29\text{--}0.50$) by `4.1–5.3×`. Combining RT-invariant $1/f$ (`[Kiene2024]`) with shot noise shifts $f_c$ to `186.93 MHz` (`85.81 uVrms`), while `[Hart2020]` Pelgrom scaling raises $\sigma_{V_{OS}}$ `+48.7%` (`3.16 → 4.70 mV`).
- **Phase 6 (16 nm FinFET OSDI):** At `0.8 V` (`5.1×` lower $CV_{DD}^2$ energy), `bsimcmg.osdi` delivers higher normalized noise margins (`47.5% / 45.4%`) and `31,600×` leakage suppression. Keeping `VSAT` fixed while boosting `U0` (`4× / 1.8×`) leaves `tpd` flat (`5.27 → 5.36 ps`), confirming `[Pahwa2021]`'s cubic $V_{SAT}(T)$ modeling requirement.

---

## Visual Results Gallery

| 5T-OTA Open-Loop Bode & ICMR (`fig5_1_bode_icmr.png`) | 5T-OTA Noise PSD & Physics Overlays (`fig5_3_noise_psd_overlays.png`) |
| :---: | :---: |
| ![5T-OTA Bode & ICMR](phase5_analog/results/fig5_1_bode_icmr.png) | ![5T-OTA Noise Overlays](phase5_analog/results/fig5_3_noise_psd_overlays.png) |

| 5T-OTA KLayout Physical View (`DRC=0, LVS Match`) | SKY130 130 nm vs. 16 nm FinFET OSDI VTC |
| :---: | :---: |
| ![5T-OTA KLayout](phase5_analog/layout/ota5t_cryo_klayout.png) | ![Planar vs FinFET VTC](phase6_finfet/results/fig6_1_planar_vs_finfet_vtc.png) |

*(Additional plots: [baseline_300k.png](baseline_300k.png), [phase2_idvg_cryo.png](phase2_idvg_cryo.png), [phase2_lit_overlay.png](phase2_lit_overlay.png), [phase3_inverter.png](phase3_inverter.png), [phase3_ring_osc.png](phase3_ring_osc.png), [inv_cryo_klayout.png](phase4_layout/inv_cryo_klayout.png), and [fig5_2_bias_stress.png](phase5_analog/results/fig5_2_bias_stress.png).)*

---

## Key Modeling Pitfalls & Limitations

1. **BSIM4 Binning & Per-Instance Overrides:** SKY130 `L = 0.5u` (`model.32` / `model.23`) carries non-zero binned `l/w/p` temperature sub-terms (`lute, wute, pute, lkt1, wkt1, pkt1, kt2...`) and instantiates **per-instance** model copies (`xm1:...`, `xm2:...`). All 13 terms must be zeroed per instance (`foreach inst ...`), and `delvto` must be recalibrated per `(W, L)` bin (`+0.0587 / +0.0968` NMOS, `-0.1126 / -0.1638` PMOS for `L=0.5u`).
2. **Container Init & Solver Gotcha:** In `hpretl/iic-osic-tools`, `SPICE_USERINIT_DIR` defaults to `ihp-sg13g2`. Subdirectory SKY130 runs must override `SPICE_USERINIT_DIR` to `phase5_analog/netlists` (`ngbehavior=hsa`, `enable_noisy_r`) and pass `.options sparse` for `.noise` (KLU does not support `.noise` in `ngspice-47`).
3. **Unmodeled Cryo Effects in Stock BSIM4:** BSIM4 `T_eff = 40.2 K` matches the 4.2 K shot-noise band coincidentally via $k_BT_{\text{eff}}$ rather than $2qI_DF$, omits `[Kiene2024]` systematic Lorentzians (`100 Hz–50 kHz`), omits `[Hart2020]` cryogenic Pelgrom scaling in `tt`, and excludes dynamic self-heating and thick-oxide kink.

---

## Repository Structure

```text
cryo-cmos-sky130-to-finfet/
│
├── README.md                                  ← this file
├── .gitignore                                 ← excludes temp .log/.ext/raw .txt dumps
├── .spiceinit                                 ← root ngspice HSA compatibility init
│
├── docs/
│   ├── Cryo_CMOS_Report.pdf                   ← compiled 4-page technical report
│   ├── Cryo_CMOS_Report.md                    ← Markdown source of technical report
│   └── literature_context.md                  ← verified 11-paper citation corpus
│
├── baseline_300k.spice / cryo_sweep.spice     ← Phases 1–2 device characterization
├── phase3_digital.spice                       ← Phase 3 inverter & 5-stage RO
├── extract_cryo.ipynb / plot_*.ipynb          ← Phases 1–3 extraction & plotting
│
├── phase4_layout/                             ← Phase 4 SKY130 inverter Magic/GDS/LVS/PEX
│   ├── auto_inv.tcl / inv_cryo.{mag,gds}      ← DRC=0 full-cell layout
│   ├── inv_cryo_{sch,lvs,pex}.spice           ← LVS & parasitic-extracted netlists
│   ├── lvs_report.txt / tb_inv_pex.spice      ← Netgen LVS pass & PEX testbench
│   └── inv_cryo_klayout.png                   ← KLayout render
│
├── phase5_analog/                             ← Phase 5 L=0.5u 5T-OTA + noise/mismatch
│   ├── netlists/                              ← 00_bin_check, 01_ac_noise, 02_icmr, 03_bias_stress
│   ├── scripts/                               ← calibrate_0p5u.py, analyze_phase5.py, run_phase5.sh
│   ├── layout/                                ← gen_ota5t_magic.py, build_ota5t.sh, DRC=0/LVS/PEX, PNG
│   └── results/                               ← phase5_summary.csv & fig5_1..3 PNGs
│
└── phase6_finfet/                             ← Phase 6 16 nm BSIM-CMG OSDI benchmark
    ├── netlists/finfet_inv_baseline.spice     ← OSDI FinFET inverter (300 K & 4.2 K)
    ├── scripts/analyze_finfet.py              ← planar vs FinFET comparison script
    └── results/                               ← finfet_summary.csv & fig6_1 PNG
```

---

## Prerequisites & Quick Start

All simulations, DRC, LVS, and plots run inside Docker using [`hpretl/iic-osic-tools`](https://github.com/iic-jku/iic-osic-tools):

```bash
# 1. Clone repository
git clone https://github.com/priyanshu0915/cryo-cmos-sky130-to-finfet.git
cd cryo-cmos-sky130-to-finfet

# 2. Run full Phase 5 pipeline (bin check, 5T-OTA OP/AC/Noise, ICMR, bias-stress, CSV & plots)
docker run --rm -v "$(pwd):/foss/designs/cryo_mos" -w /foss/designs/cryo_mos hpretl/iic-osic-tools \
  --skip bash phase5_analog/scripts/run_phase5.sh

# 3. Rebuild Phase 5 5T-OTA layout (Magic DRC=0 + Netgen LVS + PEX + KLayout PNG)
docker run --rm -v "$(pwd):/foss/designs/cryo_mos" -w /foss/designs/cryo_mos/phase5_analog/layout \
  hpretl/iic-osic-tools --skip bash build_ota5t.sh

# 4. Run Phase 6 16 nm BSIM-CMG OSDI FinFET comparison
docker run --rm -v "$(pwd):/foss/designs/cryo_mos" -w /foss/designs/cryo_mos hpretl/iic-osic-tools \
  --skip bash -c "cd phase6_finfet/netlists && ngspice -b finfet_inv_baseline.spice -o ../results/finfet_inv_baseline.log && cd /foss/designs/cryo_mos && python3 phase6_finfet/scripts/analyze_finfet.py"
```

---

## Citations

- `[Patra2018]` B. Patra et al., *IEEE J. Solid-State Circuits*, vol. 53, no. 1, pp. 309–321, Jan. 2018. DOI: `10.1109/JSSC.2017.2737549`.
- `[Incandela2018]` R. M. Incandela et al., *IEEE J. Electron Devices Soc.*, vol. 6, pp. 996–1006, Apr. 2018.
- `[Beckers2018]` A. Beckers, F. Jazaeri, and C. Enz, *IEEE J. Electron Devices Soc.*, vol. 6, pp. 1007–1018, 2018.
- `[Bohuslavskyi2019]` H. Bohuslavskyi et al., *IEEE Electron Device Lett.*, vol. 40, no. 5, pp. 784–787, May 2019.
- `[Hart2020]` P. A. 't Hart et al., *IEEE J. Electron Devices Soc.*, vol. 8, pp. 797–806, Apr. 2020. DOI: `10.1109/JEDS.2020.2988730`.
- `[Peng2021]` Y. Peng, A. Ruffino, and E. Charbon, *IEEE J. Solid-State Circuits*, 2021. DOI: `10.1109/JSSC.2021.3073068`.
- `[Ohmori2023]` K. Ohmori and S. Amakawa, *Proc. IEEE EDTM*, pp. 1–3, 2023. DOI: `10.1109/EDTM55494.2023.10103124`.
- `[Kiene2024]` G. Kiene et al., *arXiv:2405.17685*, May 2024.
- `[Han2021]` H.-C. Han et al., *Proc. IEEE ESSDERC*, pp. 71–74, Sep. 2021. DOI: `10.1109/ESSDERC53440.2021.9631805`.
- `[Pahwa2021]` G. Pahwa et al., *IEEE Trans. Electron Devices*, vol. 68, no. 9, pp. 4223–4230, Sep. 2021. DOI: `10.1109/TED.2021.3097971`.
- `[Catapano2024]` E. Catapano et al., *Proc. IEEE ESSERC*, pp. 341–344, Sep. 2024. DOI: `10.1109/ESSERC62670.2024.10719438`.
