* Exp 5.1 + 5.3: SKY130 5T-OTA Open-Loop OP, AC & Broadband Noise
* Run from phase5_analog/netlists with SPICE_USERINIT_DIR pointing to phase5_analog/netlists

.lib "/foss/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice" tt
.options gmin=1e-16 abstol=1e-16

* --- Supplies & Bias ---
Vdd     vdd     0 1.8
Vdd_ref vdd_ref 0 1.8
Vcm     vcm     0 1.15
Iref    vdd_ref vbias 40u

* --- Pure Differential AC/Noise Input + DC Unity-Gain Servo ---
Vid  in_diff 0 dc 0 ac 1
Ep   vinp    vcm in_diff 0  0.5
En   vinn_ac vcm in_diff 0 -0.5
Lfb  vout    vinn 1G
Cfb  vinn    vinn_ac 1k

* --- 5T-OTA Core + Mirror Reference M6 ---
* M1 (left input), M2 (right input): W=10, L=0.5, nf=4 -> model.32
Xm1 vd1  vinp vtail 0 sky130_fd_pr__nfet_01v8 L=0.5 W=10 nf=4
+ ad='int((nf+1)/2) * W/nf * 0.29' as='int((nf+2)/2) * W/nf * 0.29'
+ pd='2*int((nf+1)/2) * (W/nf + 0.29)' ps='2*int((nf+2)/2) * (W/nf + 0.29)'
+ nrd='0.29 / W' nrs='0.29 / W' sa=0 sb=0 sd=0 mult=1 m=1

Xm2 vout vinn vtail 0 sky130_fd_pr__nfet_01v8 L=0.5 W=10 nf=4
+ ad='int((nf+1)/2) * W/nf * 0.29' as='int((nf+2)/2) * W/nf * 0.29'
+ pd='2*int((nf+1)/2) * (W/nf + 0.29)' ps='2*int((nf+2)/2) * (W/nf + 0.29)'
+ nrd='0.29 / W' nrs='0.29 / W' sa=0 sb=0 sd=0 mult=1 m=1

* M3 (diode load), M4 (mirror load): W=16, L=0.5, nf=4 -> model.23
Xm3 vd1  vd1 vdd vdd sky130_fd_pr__pfet_01v8 L=0.5 W=16 nf=4
+ ad='int((nf+1)/2) * W/nf * 0.29' as='int((nf+2)/2) * W/nf * 0.29'
+ pd='2*int((nf+1)/2) * (W/nf + 0.29)' ps='2*int((nf+2)/2) * (W/nf + 0.29)'
+ nrd='0.29 / W' nrs='0.29 / W' sa=0 sb=0 sd=0 mult=1 m=1

Xm4 vout vd1 vdd vdd sky130_fd_pr__pfet_01v8 L=0.5 W=16 nf=4
+ ad='int((nf+1)/2) * W/nf * 0.29' as='int((nf+2)/2) * W/nf * 0.29'
+ pd='2*int((nf+1)/2) * (W/nf + 0.29)' ps='2*int((nf+2)/2) * (W/nf + 0.29)'
+ nrd='0.29 / W' nrs='0.29 / W' sa=0 sb=0 sd=0 mult=1 m=1

* M5 (tail sink), M6 (diode reference): W=20, L=0.5, nf=8 -> model.32
Xm5 vtail vbias 0 0 sky130_fd_pr__nfet_01v8 L=0.5 W=20 nf=8
+ ad='int((nf+1)/2) * W/nf * 0.29' as='int((nf+2)/2) * W/nf * 0.29'
+ pd='2*int((nf+1)/2) * (W/nf + 0.29)' ps='2*int((nf+2)/2) * (W/nf + 0.29)'
+ nrd='0.29 / W' nrs='0.29 / W' sa=0 sb=0 sd=0 mult=1 m=1

Xm6 vbias vbias 0 0 sky130_fd_pr__nfet_01v8 L=0.5 W=20 nf=8
+ ad='int((nf+1)/2) * W/nf * 0.29' as='int((nf+2)/2) * W/nf * 0.29'
+ pd='2*int((nf+1)/2) * (W/nf + 0.29)' ps='2*int((nf+2)/2) * (W/nf + 0.29)'
+ nrd='0.29 / W' nrs='0.29 / W' sa=0 sb=0 sd=0 mult=1 m=1

* Capacitive load
CL vout 0 500f
