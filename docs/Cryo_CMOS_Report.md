# Cryogenic CMOS Characterization, Circuit Design, Noise Modeling & Technology Scaling (300 K to 4.2 K)

**Platform:** SkyWater SKY130 (`130 nm` Bulk CMOS, BSIM4) & `16 nm` FinFET (OSDI BSIM-CMG) | **Toolchain:** `ngspice-47`, Magic VLSI, Netgen LVS, KLayout, Python (`hpretl/iic-osic-tools`)

---

## 1. Executive Summary & System Motivation

Large-scale fault-tolerant quantum processors require control and readout electronics placed directly at the `4 K` cryogenic stage to break the wiring bottleneck to room-temperature (RT) racks. Because `4 K` cryocoolers provide only a few watts of cooling capacity (compared to `< 1 mW` below `100 mK`), scalable quantum architectures targeting `> 1,000` qubits impose a strict power budget of **`~1 mW/qubit`** `[Patra2018]`. Standard foundry PDKs, however, are extracted around `300 K` (`-40 °C` to `125 °C`): extrapolating BSIM4 compact models directly to `4.2 K` causes unphysical subthreshold slope (`SS`) collapse, runaway mobility, and erroneous threshold shifts `[Incandela2018, Beckers2018]`.

Across six structured phases, this project establishes an open-source, physically calibrated cryogenic simulation and layout flow for **SKY130 (`130 nm` bulk CMOS)** at `300 K`, `77 K`, and `4.2 K`, validates digital and post-layout behavior, designs and verifies a `5T` Operational Transconductance Amplifier (OTA) with analytical cryo-noise and Pelgrom mismatch overlays, and benchmarks bulk CMOS against a **`16 nm` FinFET (`bsimcmg.osdi`)** inverter.

---

## 2. Cryogenic Device Calibration & Digital/PEX Validation (Phases 1–4)

### 2.1 Effective-Temperature BSIM4 Methodology (`L = 0.15 um`)
Below `~40 K`, MOSFET subthreshold swing saturates rather than following the classical Boltzmann limit (`0.83 mV/dec` at `4.2 K`) due to exponential conduction/valence band-tail states `[Bohuslavskyi2019]`. To prevent `ngspice` numerical collapse and capture band-tail `SS` saturation, we adopt the effective temperature $T_{\text{eff}} = \sqrt{T^2 + T_0^2}$ with $T_0 = 40\text{ K}$ (`77 K` $\rightarrow T_{\text{eff}} = 86.8\text{ K}$, `4.2 K` $\rightarrow T_{\text{eff}} = 40.2\text{ K}$), disable BSIM4's RT temperature-extrapolation parameters (`ute = 0`, `kt1 = 0`, `kt1l = 0`), and calibrate `delvto` and `mulu0` against published bulk cryo measurements `[Incandela2018, Beckers2018]`:

| Device (`W=1u, L=0.15u`) | Temp (K) | `T_eff` (K) | `Vth_CC` (V) | `ΔVth` (mV) | `SS` (mV/dec) | `n` | Peak `gm_sat` (`uS`) | `Ion` (`uA`) | `Ion / Ioff` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **SKY130 NMOS** | `300.0` | `300.0` | `0.693` | `+0` | `86.8` | `1.5` | `533.8` (`1.00×`) | `501.2` | `2.05e9` |
| **SKY130 NMOS** | `77.0` | `86.8` | `0.797` | `+105` | `40.7` | `2.7` | `686.4` (`1.29×`) | `654.1` | `6.43e10` |
| **SKY130 NMOS** | `4.2` | `40.2` | `0.850` | `+157` | `23.1` | `27.7` | `722.2` (`1.35×`) | `679.1` | `6.67e10` |
| **SKY130 PMOS** | `300.0` | `300.0` | `0.761` | `+0` | `95.0` | `1.6` | `240.1` (`1.00×`) | `200.7` | `6.37e5` |
| **SKY130 PMOS** | `77.0` | `86.8` | `0.914` | `+153` | `47.0` | `3.1` | `374.7` (`1.56×`) | `290.3` | `2.14e8` |
| **SKY130 PMOS** | `4.2` | `40.2` | `0.967` | `+206` | `21.2` | `25.4` | `394.9` (`1.64×`) | `305.0` | `2.25e8` |

The extracted `SS` saturation (`23.1 mV/dec` NMOS, `21.2 mV/dec` PMOS) and `ΔVth` shifts (`+157 mV` NMOS, `+206 mV` PMOS) closely track `160 nm` and `28 nm` bulk measurements `[Incandela2018, Beckers2018]`.

### 2.2 Pre-Layout & Post-Layout Digital Verification (Phases 3–4)
Using the calibrated model on a SKY130 CMOS inverter (`Wn = 1u`, `Wp = 2u`, `L = 0.15u`, `CL = 10 fF`, `Vdd = 1.8 V`, `tr/tf = 20 ps`) and a 5-stage Ring Oscillator (`CL = 10 fF/stage`):

- **Pre-Layout Inverter:** Propagation delay `tpd` improves from `32.95 ps` (`300 K`) $\rightarrow$ `25.02 ps` (`77 K`) $\rightarrow$ `24.10 ps` (`4.2 K`), a **`-26.9%`** speedup. VTC gain `|Av|` sharpens from `12.1` to `22.4`, noise margins widen (`NM_L: 0.672 → 0.779 V`; `NM_H: 0.754 → 0.836 V`), and average static leakage `I_leak,avg` drops **`232×`** (`315.2 pA → 1.36 pA`), hitting a `77 K` floor due to `SS` saturation.
- **5-Stage Ring Oscillator (`Vdd = 1.8 V`):** Oscillation frequency rises **`+78.6%`** (`1.731 → 2.947 → 3.092 GHz`, `tpd/stage = 57.77 → 32.34 ps`), while average power increases **`+73.0%`** (`438.0 → 757.6 uW`), underscoring that cryo-CMOS speedups at fixed `Vdd` directly consume cryogenic power headroom.
- **Full-Cell Layout & PEX (Phase 4):** Drawn in Magic (`inv_cryo.mag`, `DRC = 0`, Netgen LVS matched uniquely), parasitic extraction (`inv_cryo_pex.spice`) adds `+11.8%` to `+12.4%` delay overhead (`36.85 → 28.08 → 27.09 ps`), preserving a **`-26.5%`** cryogenic speedup—corroborating `[Patra2018]`'s `20%` cryo inverter speedup (`38.3 → 30.6 ps`) on `160 nm` bulk CMOS.

---

## 3. Analog 5T-OTA Design, Physical Layout & Cryo Pitfalls (Phase 5)

### 3.1 Critical SKY130 BSIM4 Analog Binning & Subcircuit Gotchas
Moving from minimum-length digital (`L = 0.15u`, `model.62`) to analog channel length (`L = 0.5u`) uncovered three critical PDK traps caught by Exp 5.0 (`00_bin_check_0p5u.spice`):
1. **Sign/Magnitude Bin Dependence of `delvto`:** In `model.62` (`L=0.15u`, `vth0 = 0.032 V`), `Phi_s(T)` shifts `Vth` up by `+271 mV` at `77 K` even with `kt1=0`, so negative `delvto = -0.24` yields a net positive shift. On `L=0.5u` (`model.32` NMOS `vth0 = 0.573 V`, `model.23` PMOS `vth0 = -1.093 V`), applying `-0.24 / +0.21` pushed `Vth` in the **wrong direction** (`-209 mV` / `-218 mV`). Recalibrating `delvto` to **`+0.0587 / +0.0968 V`** (NMOS) and **`-0.1126 / -0.1638 V`** (PMOS) matched Option 1 targets (`+105 / +157 mV` NMOS, `+153 / +206 mV` PMOS) within `0.1 mV`.
2. **Binned Temperature Sub-Terms & Per-Instance Models:** Both `model.32` and `model.23` carry non-zero length/width temperature coefficients (`lute, wute, pute, lkt1, wkt1, pkt1, kt2, lkt2, wkt2, pkt2`). Moreover, SKY130 subcircuits instantiate **per-instance model copies** (`xm1:...`, `xm2:...`), so all 13 terms must be zeroed on **every** transistor instance (`foreach inst ...`).
3. **Docker `SPICE_USERINIT_DIR` & KLU Noise Limit:** Subdirectory runs must point `SPICE_USERINIT_DIR` to a SKY130 `.spiceinit` (`ngbehavior=hsa`, `enable_noisy_r`) to avoid meter-scale `W/L` interpretation, and `.options sparse` is required because `ngspice-47` KLU does not support `.noise`.

### 3.2 5T-OTA Performance, ICMR Squeeze & Fixed-Bias Collapse
All OTA transistors share strictly two calibrated bins (`M1/M2: 10/0.5 nf=4` and `M5/M6: 20/0.5 nf=8` on `model.32`; `M3/M4: 16/0.5 nf=4` on `model.23`, `Vdd = 1.8 V`, `Vcm = 1.15 V`, `CL = 500 fF`, `Iref = 40 uA`). All six transistors remain cleanly in saturation (`|Vds| - |Vdsat| > 253 mV`) across all three temperatures:

| Mode & Temp | `Itail` | `P_core` | `gm1` (`gm1/Id1`) | `Av0` (dB) | `GBW` | `PM` (°) | `FoM` (`MHz·pF/mW`) | `ICMR` (`5mV` / `20mV`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Const-Iref (300 K)** | `38.15 uA` | `68.67 uW` | `325.4 uS` (`16.7`) | `36.94` | `95.70 MHz` | `83.42` | `696.9` | `0.275 V` / `0.655 V` |
| **Const-Iref (77 K)** | `36.87 uA` | `66.37 uW` | `597.8 uS` (`31.3`) | `39.31` | `173.90 MHz` | `82.21` | `1310.1` | `0.270 V` / `0.640 V` |
| **Const-Iref (4.2 K)** | `35.83 uA` | `64.49 uW` | `749.6 uS` (`40.0`) | `40.11` | `217.46 MHz` | `81.83` | `1686.1` | `0.250 V` / `0.615 V` |
| **Fixed-Vb (77 K)** | `6.50 uA` | `11.70 uW` | `170.6 uS` | `39.45` | `47.65 MHz` | `83.76` | `—` | `—` |
| **Fixed-Vb (4.2 K)** | **`48.91 nA`** | `88.04 nW` | **`3.0 uS`** | `38.44` | **`698.88 kHz`** | `85.83` | `—` | `—` |

![5T-OTA Bode & ICMR](../phase5_analog/results/fig5_1_bode_icmr.png)

- **ICMR Headroom Trade-Off:** Under constant-`Iref` biasing, `GBW` increases `2.27×` and `FoM` increases `2.42×` (`697 → 1686 MHz·pF/mW`) at slightly lower power (`68.7 → 64.5 uW`). Meanwhile, `Vcm,min` rises `+50 mV` (`0.800 → 0.850 V`) because `+157 mV` $\Delta V_{th,n}$ is only partly offset by `Vdsat,1 + Vdsat,5` shrinking `-106 mV` (`187 → 81 mV`), contracting the `5 mV` precision ICMR by `-9.1%` and the `20 mV` `M4`-triode boundary (`~1.46 V`) by `-6.1%` (motivating LVT cascodes `[Peng2021]`).
- **Fixed RT Bias Freeze-Out:** Holding the `300 K` gate bias (`Vbias = 0.6954 V`) causes `Vth,5` (`0.727 V` at `4.2 K`) to exceed `Vbias`, pushing `M5` into subthreshold: `Itail` collapses **`779×`** (`38.12 uA → 48.91 nA`) and `GBW` falls **`311×` slower** (`699 kHz` vs `217.5 MHz`), directly justifying tunable constant-$g_m$/IDAC biasing `[Patra2018]`.

### 3.3 Physical OTA Layout (`ota5t_cryo.mag`)
A symmetric 3-row Magic layout (`phase5_analog/layout/ota5t_cryo.mag`) placing `M3/M4` in a shared N-well above `M1/M2` and centered `M5/M6` tail devices achieved **`DRC = 0`**, **Netgen LVS unique match** (`24→4` NMOS, `8→2` PMOS, 8 nets, 6 pins), and full `PEX` extraction (`ota5t_cryo_pex.spice`).

---

## 4. Cryogenic Noise & Mismatch Physics vs. Stock BSIM4 (Phase 5 Overlays)

![5T-OTA Noise Overlays](../phase5_analog/results/fig5_3_noise_psd_overlays.png)

| Noise / Offset Metric | `300 K` | `77 K` | `4.2 K` (BSIM4 Sim) | `4.2 K` (Analytical Physics Overlay) | Physical Mechanism & Model Gap |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **White Floor @ `100 MHz`** | `16.89 nV/√Hz` | `7.31 nV/√Hz` | `4.79 nV/√Hz` | `0.846 nV/√Hz` (naive thermal) vs. **`3.44–4.52 nV/√Hz`** (shot) | For $V_{DS} > 2k_BT/q = 0.72\text{ mV}$, shot noise $2qI_DF$ ($F=0.29\text{--}0.50$) exceeds naive `4.2 K` thermal by **`4.1–5.3×`** (`16.6–28.6×` PSD) `[Ohmori2023]`. BSIM4 `T_eff=40.2 K` lands near the shot band coincidentally. |
| **`1/f` Corner `f_c`** | `4.30 MHz` | `16.57 MHz` | `37.06 MHz` (`8.6×`) | **`186.93 MHz`** (Hybrid) | `[Kiene2024]` shows NMOS `1/f` stays flat/higher at `4.2 K` with a systematic `100 Hz–50 kHz` Lorentzian ($E_b=2.3\text{--}5.9\text{ meV}$), whereas BSIM4 (`fnoimod=1`) optimistically drops `10 Hz` noise `-37.5%` (`3919 → 2449 nV/√Hz`). |
| **Int. RMS (`10 Hz–10 MHz`)** | `99.24 uVrms` | `64.85 uVrms` | `53.85 uVrms` | **`85.81 uVrms`** (Hybrid) | Retaining `300 K` `1/f` + `F=0.29` shot floor (`[Kiene2024]` + `[Ohmori2023]`) raises realistic RMS noise `+59%` over BSIM4. |
| **DC Offset $\sigma_{V_{OS}}$** | `3.161 mV` | `—` | `0 mV` (`tt`) | **`4.700 mV`** (`+48.7%`) | Applying `[Hart2020]` Pelgrom scaling ($A_{VT}: 6.5\to 9.7$, $4.6\to 6.8\text{ mV}\cdot\mu\text{m}$; $A_\beta$ `2.8–3.1×`) raises $3\sigma_{V_{OS}}$ from `9.48` to `14.10 mV`, though higher `gm1/Id1` (`40 V⁻¹`) suppresses the $A_\beta$ term. |

---

## 5. Cross-Technology Synthesis: SKY130 Planar vs. 16 nm FinFET vs. 28 nm FD-SOI (Phase 6)

### 5.1 Exploratory `16 nm` FinFET (`bsimcmg.osdi`) Benchmark
To directly contrast planar bulk BSIM4 against multi-gate scaling, we simulated a `16 nm` FinFET inverter (`L=16n, TFIN=10n, HFIN=24n, NFIN=2/3`, `Vdd=0.8 V`, `CL=1 fF`, geometry & `U0` ratios from `[Han2021]`) using the precompiled `bsimcmg.osdi` (`bsimcmg_va`) model in `ngspice-47`:

| Technology (`Vdd`) | Temp | `V_M` (V) | `NM_L` (`% Vdd`) | `NM_H` (`% Vdd`) | `|Av|` | `tpd` (ps) | `I_leak,avg` (pA) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **16 nm FinFET (`0.8 V`, OSDI)** | `300 K` | `0.416` | `0.328 V` (`41.0%`) | `0.292 V` (`36.4%`) | `10.39` | `5.27` | `344.5` |
| **16 nm FinFET (`0.8 V`, OSDI)** | `4.2 K` | `0.408` | `0.380 V` (`47.5%`) | `0.363 V` (`45.4%`) | `23.41` | `5.36` | **`0.0109`** |
| **130 nm SKY130 (`1.8 V`, BSIM4)** | `300 K` | `0.879` | `0.672 V` (`37.3%`) | `0.754 V` (`41.9%`) | `12.09` | `32.95` | `315.2` |
| **130 nm SKY130 (`1.8 V`, BSIM4)** | `4.2 K` | `0.870` | `0.779 V` (`43.3%`) | `0.836 V` (`46.4%`) | `22.40` | `24.10` | `1.357` |

At `0.8 V` (`5.1×` lower $CV_{DD}^2$ switching energy per unit capacitance), the `16 nm` FinFET achieves superior `4.2 K` normalized noise margins (`47.5% / 45.4%`) and **`31,600×`** leakage suppression. Crucially, modifying only `PHIG` (`+120 mV`) and `U0` (`4× / 1.8×`) leaves `tpd` flat (`5.27 → 5.36 ps`), experimentally confirming `[Pahwa2021]`'s insight that velocity-saturated `16 nm` FinFETs require cubic $V_{SAT}(T)$, $M_{EXP}(T)$, and $K_{SATIV}(T)$ polynomials to reproduce cryo drive-current speedup.

### 5.2 Comparative Architecture & Compact-Model Trade-Offs

| Metric / Bottleneck | Planar Bulk SKY130 (`130 nm`, Measured Sim) | Commercial `16 nm` FinFET (Lit. + OSDI) | `28 nm` FD-SOI (Literature) |
| :--- | :--- | :--- | :--- |
| **$\Delta V_{th}$ & Headroom** | `+157 / +206 mV`; ICMR `-6.1%`; fixed-bias $I_{\text{tail}}$ `-779×` | `+120 mV` (`2.95 K`); ULVT metal gates preserve low-$V_{DD}$ `[Han2021]` | `+200 mV` (`4.3 K`), dynamically canceled by back-gate bias `[Pahwa2021]` |
| **`SS` Saturation** | `21–23 mV/dec` ($n \approx 25\text{--}28$); $I_{\text{leak}}$ drops `232×` | `5.2 mV/dec` (`L=240 nm`); `18–20 mV/dec` (`L=16 nm`, tunneling) `[Han2021, Catapano2024]` | `~12–13 mV/dec` (`L=2u`, band-tail & Coulomb scattering) `[Bohuslavskyi2019, Pahwa2021]` |
| **Mismatch ($\sigma_{V_{OS}}$)** | Pelgrom OTA $\sigma_{V_{OS}}$ `+48.7%` (`3.16 → 4.70 mV`) `[Hart2020]` | Saturation $\sigma(\Delta V_{th})$ `+14–16%`, $\sigma(\Delta\beta/\beta)^*$ flat (`4.8→4.5%`) `[Catapano2024]` | Beats bulk at RT, outperformed by `16 nm` FinFET down to `4.2 K` `[Catapano2024]` |
| **Compact Modeling** | Per-instance `altermod` + per-bin `delvto`/`mulu0` in BSIM4 | Global cryo `BSIM-CMG` ($T_{\text{eff}}$, logistic $\Delta V_{th}$, cubic $V_{SAT}(T)$) `[Pahwa2021]` | Global cryo `BSIM-IMG` with asymmetric $U_{DS}/U_{DD}$ Coulomb terms `[Pahwa2021]` |

---

## 6. Conclusions & Future Work

1. **Circuit Design Rules:** Bulk cryo-CMOS circuits must replace fixed-voltage mirrors with constant-$g_m$/IDAC references `[Patra2018]`, size differential pairs for `+160–210 mV` $|V_{th}|$ headroom loss (or use LVT devices `[Peng2021]`), and account for `>100 MHz` `1/f` corners `[Kiene2024]` plus shot-noise white floors `[Ohmori2023]` and `+49%` Pelgrom offset degradation `[Hart2020]`.
2. **Next Steps:** (a) Run post-layout transient/AC/noise simulations on the extracted `ota5t_cryo_pex.spice` netlist; (b) fit `[Pahwa2021]` cubic $V_{SAT}(T)$ and smooth $T_{\text{eff}}$ parameters into a Verilog-A/OSDI `BSIM-CMG` model; and (c) validate SKY130 cryo `noia/noib/noic` and thick-oxide kink models against cryogenic wafer probe data.

---

## References
`[Patra2018]` B. Patra et al., *IEEE JSSC*, 53(1):309–321, 2018. | `[Incandela2018]` R. M. Incandela et al., *IEEE JEDS*, 6:996–1006, 2018. | `[Beckers2018]` A. Beckers et al., *IEEE JEDS*, 6:1007–1018, 2018. | `[Bohuslavskyi2019]` H. Bohuslavskyi et al., *IEEE EDL*, 40(5):784–787, 2019. | `[Hart2020]` P. A. 't Hart et al., *IEEE JEDS*, 8:797–806, 2020. | `[Peng2021]` Y. Peng et al., *IEEE JSSC*, 2021. | `[Ohmori2023]` K. Ohmori & S. Amakawa, *IEEE EDTM*, 2023. | `[Kiene2024]` G. Kiene et al., *arXiv:2405.17685*, 2024. | `[Han2021]` H.-C. Han et al., *IEEE ESSDERC*, pp. 71–74, 2021. | `[Pahwa2021]` G. Pahwa et al., *IEEE TED*, 68(9):4223–4230, 2021. | `[Catapano2024]` E. Catapano et al., *IEEE ESSERC*, pp. 341–344, 2024.
