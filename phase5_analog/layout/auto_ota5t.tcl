# SKY130 5T-OTA + M6 Tail Mirror (Phase 5 Analog Layout)
# M1,M2: 10/0.5 (nf=4) | M3,M4: 16/0.5 (nf=4) | M5,M6: 20/0.5 (nf=8)
cellname rename (UNNAMED) ota5t_cryo
tech unlock *
snap user

# --- M3: Wf=4.0, nf=4, L=0.5 ---
box -6.000um 11.200um -1.750um 15.200um; paint pdiff
box -5.860um 11.300um -5.690um 15.100um; paint pdiffc
box -5.860um 11.200um -5.690um 15.200um; paint locali
box -4.910um 11.300um -4.740um 15.100um; paint pdiffc
box -4.910um 11.200um -4.740um 15.200um; paint locali
box -3.960um 11.300um -3.790um 15.100um; paint pdiffc
box -3.960um 11.200um -3.790um 15.200um; paint locali
box -3.010um 11.300um -2.840um 15.100um; paint pdiffc
box -3.010um 11.200um -2.840um 15.200um; paint locali
box -2.060um 11.300um -1.890um 15.100um; paint pdiffc
box -2.060um 11.200um -1.890um 15.200um; paint locali
box -5.550um 10.500um -5.050um 15.400um; paint poly
box -4.600um 10.500um -4.100um 15.400um; paint poly
box -3.650um 10.500um -3.150um 15.400um; paint poly
box -2.700um 10.500um -2.200um 15.400um; paint poly
box -5.550um 10.500um -2.200um 10.700um; paint poly
# --- M4: Wf=4.0, nf=4, L=0.5 ---
box 1.750um 11.200um 6.000um 15.200um; paint pdiff
box 1.890um 11.300um 2.060um 15.100um; paint pdiffc
box 1.890um 11.200um 2.060um 15.200um; paint locali
box 2.840um 11.300um 3.010um 15.100um; paint pdiffc
box 2.840um 11.200um 3.010um 15.200um; paint locali
box 3.790um 11.300um 3.960um 15.100um; paint pdiffc
box 3.790um 11.200um 3.960um 15.200um; paint locali
box 4.740um 11.300um 4.910um 15.100um; paint pdiffc
box 4.740um 11.200um 4.910um 15.200um; paint locali
box 5.690um 11.300um 5.860um 15.100um; paint pdiffc
box 5.690um 11.200um 5.860um 15.200um; paint locali
box 2.200um 10.500um 2.700um 15.400um; paint poly
box 3.150um 10.500um 3.650um 15.400um; paint poly
box 4.100um 10.500um 4.600um 15.400um; paint poly
box 5.050um 10.500um 5.550um 15.400um; paint poly
box 2.200um 10.500um 5.550um 10.700um; paint poly
box -6.600um 10.700um 6.600um 16.800um; paint nwell
box -6.000um 15.850um 6.000um 16.250um; paint nsubdiff
box -5.850um 15.965um 5.850um 16.135um; paint nsubdiffcont
box -6.000um 15.850um 6.000um 16.250um; paint locali
box -6.200um 15.750um 6.200um 16.350um; paint metal1
box -5.770um 15.880um -5.430um 16.220um; paint locali
box -5.685um 15.965um -5.515um 16.135um; paint viali
box -5.770um 15.880um -5.430um 16.220um; paint metal1
box -2.170um 15.880um -1.830um 16.220um; paint locali
box -2.085um 15.965um -1.915um 16.135um; paint viali
box -2.170um 15.880um -1.830um 16.220um; paint metal1
box 1.830um 15.880um 2.170um 16.220um; paint locali
box 1.915um 15.965um 2.085um 16.135um; paint viali
box 1.830um 15.880um 2.170um 16.220um; paint metal1
box 5.430um 15.880um 5.770um 16.220um; paint locali
box 5.515um 15.965um 5.685um 16.135um; paint viali
box 5.430um 15.880um 5.770um 16.220um; paint metal1
# --- M1: Wf=2.5, nf=4, L=0.5 ---
box -6.000um 5.800um -1.750um 8.300um; paint ndiff
box -5.860um 5.900um -5.690um 8.200um; paint ndiffc
box -5.860um 5.800um -5.690um 8.300um; paint locali
box -4.910um 5.900um -4.740um 8.200um; paint ndiffc
box -4.910um 5.800um -4.740um 8.300um; paint locali
box -3.960um 5.900um -3.790um 8.200um; paint ndiffc
box -3.960um 5.800um -3.790um 8.300um; paint locali
box -3.010um 5.900um -2.840um 8.200um; paint ndiffc
box -3.010um 5.800um -2.840um 8.300um; paint locali
box -2.060um 5.900um -1.890um 8.200um; paint ndiffc
box -2.060um 5.800um -1.890um 8.300um; paint locali
box -5.550um 5.100um -5.050um 8.500um; paint poly
box -4.600um 5.100um -4.100um 8.500um; paint poly
box -3.650um 5.100um -3.150um 8.500um; paint poly
box -2.700um 5.100um -2.200um 8.500um; paint poly
box -5.550um 5.100um -2.200um 5.300um; paint poly
# --- M2: Wf=2.5, nf=4, L=0.5 ---
box 1.750um 5.800um 6.000um 8.300um; paint ndiff
box 1.890um 5.900um 2.060um 8.200um; paint ndiffc
box 1.890um 5.800um 2.060um 8.300um; paint locali
box 2.840um 5.900um 3.010um 8.200um; paint ndiffc
box 2.840um 5.800um 3.010um 8.300um; paint locali
box 3.790um 5.900um 3.960um 8.200um; paint ndiffc
box 3.790um 5.800um 3.960um 8.300um; paint locali
box 4.740um 5.900um 4.910um 8.200um; paint ndiffc
box 4.740um 5.800um 4.910um 8.300um; paint locali
box 5.690um 5.900um 5.860um 8.200um; paint ndiffc
box 5.690um 5.800um 5.860um 8.300um; paint locali
box 2.200um 5.100um 2.700um 8.500um; paint poly
box 3.150um 5.100um 3.650um 8.500um; paint poly
box 4.100um 5.100um 4.600um 8.500um; paint poly
box 5.050um 5.100um 5.550um 8.500um; paint poly
box 2.200um 5.100um 5.550um 5.300um; paint poly
# --- M5: Wf=2.5, nf=8, L=0.5 ---
box -4.025um 1.300um 4.025um 3.800um; paint ndiff
box -3.885um 1.400um -3.715um 3.700um; paint ndiffc
box -3.885um 1.300um -3.715um 3.800um; paint locali
box -2.935um 1.400um -2.765um 3.700um; paint ndiffc
box -2.935um 1.300um -2.765um 3.800um; paint locali
box -1.985um 1.400um -1.815um 3.700um; paint ndiffc
box -1.985um 1.300um -1.815um 3.800um; paint locali
box -1.035um 1.400um -0.865um 3.700um; paint ndiffc
box -1.035um 1.300um -0.865um 3.800um; paint locali
box -0.085um 1.400um 0.085um 3.700um; paint ndiffc
box -0.085um 1.300um 0.085um 3.800um; paint locali
box 0.865um 1.400um 1.035um 3.700um; paint ndiffc
box 0.865um 1.300um 1.035um 3.800um; paint locali
box 1.815um 1.400um 1.985um 3.700um; paint ndiffc
box 1.815um 1.300um 1.985um 3.800um; paint locali
box 2.765um 1.400um 2.935um 3.700um; paint ndiffc
box 2.765um 1.300um 2.935um 3.800um; paint locali
box 3.715um 1.400um 3.885um 3.700um; paint ndiffc
box 3.715um 1.300um 3.885um 3.800um; paint locali
box -3.575um 0.600um -3.075um 4.000um; paint poly
box -2.625um 0.600um -2.125um 4.000um; paint poly
box -1.675um 0.600um -1.175um 4.000um; paint poly
box -0.725um 0.600um -0.225um 4.000um; paint poly
box 0.225um 0.600um 0.725um 4.000um; paint poly
box 1.175um 0.600um 1.675um 4.000um; paint poly
box 2.125um 0.600um 2.625um 4.000um; paint poly
box 3.075um 0.600um 3.575um 4.000um; paint poly
box -3.575um 0.600um 3.575um 0.800um; paint poly
# --- M6: Wf=2.5, nf=8, L=0.5 ---
box -4.025um -3.200um 4.025um -0.700um; paint ndiff
box -3.885um -3.100um -3.715um -0.800um; paint ndiffc
box -3.885um -3.200um -3.715um -0.700um; paint locali
box -2.935um -3.100um -2.765um -0.800um; paint ndiffc
box -2.935um -3.200um -2.765um -0.700um; paint locali
box -1.985um -3.100um -1.815um -0.800um; paint ndiffc
box -1.985um -3.200um -1.815um -0.700um; paint locali
box -1.035um -3.100um -0.865um -0.800um; paint ndiffc
box -1.035um -3.200um -0.865um -0.700um; paint locali
box -0.085um -3.100um 0.085um -0.800um; paint ndiffc
box -0.085um -3.200um 0.085um -0.700um; paint locali
box 0.865um -3.100um 1.035um -0.800um; paint ndiffc
box 0.865um -3.200um 1.035um -0.700um; paint locali
box 1.815um -3.100um 1.985um -0.800um; paint ndiffc
box 1.815um -3.200um 1.985um -0.700um; paint locali
box 2.765um -3.100um 2.935um -0.800um; paint ndiffc
box 2.765um -3.200um 2.935um -0.700um; paint locali
box 3.715um -3.100um 3.885um -0.800um; paint ndiffc
box 3.715um -3.200um 3.885um -0.700um; paint locali
box -3.575um -3.400um -3.075um 0.000um; paint poly
box -2.625um -3.400um -2.125um 0.000um; paint poly
box -1.675um -3.400um -1.175um 0.000um; paint poly
box -0.725um -3.400um -0.225um 0.000um; paint poly
box 0.225um -3.400um 0.725um 0.000um; paint poly
box 1.175um -3.400um 1.675um 0.000um; paint poly
box 2.125um -3.400um 2.625um 0.000um; paint poly
box 3.075um -3.400um 3.575um 0.000um; paint poly
box -3.575um -0.200um 3.575um 0.000um; paint poly
box -6.000um -4.350um 6.000um -3.950um; paint psubdiff
box -5.850um -4.235um 5.850um -4.065um; paint psubdiffcont
box -6.000um -4.350um 6.000um -3.950um; paint locali
box -6.200um -4.450um 6.200um -3.850um; paint metal1
box -5.770um -4.320um -5.430um -3.980um; paint locali
box -5.685um -4.235um -5.515um -4.065um; paint viali
box -5.770um -4.320um -5.430um -3.980um; paint metal1
box -2.170um -4.320um -1.830um -3.980um; paint locali
box -2.085um -4.235um -1.915um -4.065um; paint viali
box -2.170um -4.320um -1.830um -3.980um; paint metal1
box 1.830um -4.320um 2.170um -3.980um; paint locali
box 1.915um -4.235um 2.085um -4.065um; paint viali
box 1.830um -4.320um 2.170um -3.980um; paint metal1
box 5.430um -4.320um 5.770um -3.980um; paint locali
box 5.515um -4.235um 5.685um -4.065um; paint viali
box 5.430um -4.320um 5.770um -3.980um; paint metal1
box -5.860um 15.100um -5.690um 16.050um; paint locali
box -3.960um 15.100um -3.790um 16.050um; paint locali
box -2.060um 15.100um -1.890um 16.050um; paint locali
box 1.890um 15.100um 2.060um 16.050um; paint locali
box 3.790um 15.100um 3.960um 16.050um; paint locali
box 5.690um 15.100um 5.860um 16.050um; paint locali
# --- M5 Sources -> Side Metal1 rails -> GND ---
box -3.950um 2.400um 3.950um 2.700um; paint metal1
box -3.970um 2.380um -3.630um 2.720um; paint locali
box -3.885um 2.465um -3.715um 2.635um; paint viali
box -3.960um 2.390um -3.640um 2.710um; paint metal1
box -2.070um 2.380um -1.730um 2.720um; paint locali
box -1.985um 2.465um -1.815um 2.635um; paint viali
box -2.060um 2.390um -1.740um 2.710um; paint metal1
box -0.170um 2.380um 0.170um 2.720um; paint locali
box -0.085um 2.465um 0.085um 2.635um; paint viali
box -0.160um 2.390um 0.160um 2.710um; paint metal1
box 1.730um 2.380um 2.070um 2.720um; paint locali
box 1.815um 2.465um 1.985um 2.635um; paint viali
box 1.740um 2.390um 2.060um 2.710um; paint metal1
box 3.630um 2.380um 3.970um 2.720um; paint locali
box 3.715um 2.465um 3.885um 2.635um; paint viali
box 3.640um 2.390um 3.960um 2.710um; paint metal1
box -5.350um 2.400um -3.800um 2.700um; paint metal1
box -5.350um -4.150um -5.050um 2.700um; paint metal1
box 3.800um 2.400um 5.350um 2.700um; paint metal1
box 5.050um -4.150um 5.350um 2.700um; paint metal1
# --- M6 Sources -> Bottom GND rail ---
box -3.885um -4.150um -3.715um -3.100um; paint locali
box -1.985um -4.150um -1.815um -3.100um; paint locali
box -0.085um -4.150um 0.085um -3.100um; paint locali
box 1.815um -4.150um 1.985um -3.100um; paint locali
box 3.715um -4.150um 3.885um -3.100um; paint locali
# --- VTAIL: M5 drains -> M1/M2 sources ---
box -3.000um 3.150um 3.000um 3.450um; paint metal1
box -3.020um 3.130um -2.680um 3.470um; paint locali
box -2.935um 3.215um -2.765um 3.385um; paint viali
box -3.010um 3.140um -2.690um 3.460um; paint metal1
box -1.120um 3.130um -0.780um 3.470um; paint locali
box -1.035um 3.215um -0.865um 3.385um; paint viali
box -1.110um 3.140um -0.790um 3.460um; paint metal1
box 0.780um 3.130um 1.120um 3.470um; paint locali
box 0.865um 3.215um 1.035um 3.385um; paint viali
box 0.790um 3.140um 1.110um 3.460um; paint metal1
box 2.680um 3.130um 3.020um 3.470um; paint locali
box 2.765um 3.215um 2.935um 3.385um; paint viali
box 2.690um 3.140um 3.010um 3.460um; paint metal1
box -5.925um 6.900um 5.925um 7.200um; paint metal1
box -5.945um 6.880um -5.605um 7.220um; paint locali
box -5.860um 6.965um -5.690um 7.135um; paint viali
box -5.935um 6.890um -5.615um 7.210um; paint metal1
box -4.045um 6.880um -3.705um 7.220um; paint locali
box -3.960um 6.965um -3.790um 7.135um; paint viali
box -4.035um 6.890um -3.715um 7.210um; paint metal1
box -2.145um 6.880um -1.805um 7.220um; paint locali
box -2.060um 6.965um -1.890um 7.135um; paint viali
box -2.135um 6.890um -1.815um 7.210um; paint metal1
box 1.805um 6.880um 2.145um 7.220um; paint locali
box 1.890um 6.965um 2.060um 7.135um; paint viali
box 1.815um 6.890um 2.135um 7.210um; paint metal1
box 3.705um 6.880um 4.045um 7.220um; paint locali
box 3.790um 6.965um 3.960um 7.135um; paint viali
box 3.715um 6.890um 4.035um 7.210um; paint metal1
box 5.605um 6.880um 5.945um 7.220um; paint locali
box 5.690um 6.965um 5.860um 7.135um; paint viali
box 5.615um 6.890um 5.935um 7.210um; paint metal1
box -0.200um 3.150um 0.200um 7.200um; paint metal1
# --- VD1: M1 drains <-> M3 drains <-> M3/M4 gates ---
box -5.550um 10.500um 5.550um 10.700um; paint poly
box -0.200um 10.400um 0.200um 10.800um; paint poly
box -0.085um 10.515um 0.085um 10.685um; paint polycont
box -0.170um 10.430um 0.170um 10.770um; paint locali
box -0.085um 10.515um 0.085um 10.685um; paint viali
box -0.170um 10.430um 0.170um 10.770um; paint metal1
box -4.995um 5.980um -2.755um 6.320um; paint metal2
box -4.995um 5.980um -4.655um 6.320um; paint locali
box -4.910um 6.065um -4.740um 6.235um; paint viali
box -4.985um 5.990um -4.665um 6.310um; paint metal1
box -5.015um 5.960um -4.635um 6.340um; paint metal1
box -4.965um 6.010um -4.685um 6.290um; paint via1
box -5.015um 5.960um -4.635um 6.340um; paint metal2
box -3.095um 5.980um -2.755um 6.320um; paint locali
box -3.010um 6.065um -2.840um 6.235um; paint viali
box -3.085um 5.990um -2.765um 6.310um; paint metal1
box -3.115um 5.960um -2.735um 6.340um; paint metal1
box -3.065um 6.010um -2.785um 6.290um; paint via1
box -3.115um 5.960um -2.735um 6.340um; paint metal2
box -4.995um 13.030um -2.755um 13.370um; paint metal2
box -4.995um 13.030um -4.655um 13.370um; paint locali
box -4.910um 13.115um -4.740um 13.285um; paint viali
box -4.985um 13.040um -4.665um 13.360um; paint metal1
box -5.015um 13.010um -4.635um 13.390um; paint metal1
box -4.965um 13.060um -4.685um 13.340um; paint via1
box -5.015um 13.010um -4.635um 13.390um; paint metal2
box -3.095um 13.030um -2.755um 13.370um; paint locali
box -3.010um 13.115um -2.840um 13.285um; paint viali
box -3.085um 13.040um -2.765um 13.360um; paint metal1
box -3.115um 13.010um -2.735um 13.390um; paint metal1
box -3.065um 13.060um -2.785um 13.340um; paint via1
box -3.115um 13.010um -2.735um 13.390um; paint metal2
box -4.995um 5.980um -4.655um 13.370um; paint metal2
box -0.190um 10.410um 0.190um 10.790um; paint metal1
box -0.140um 10.460um 0.140um 10.740um; paint via1
box -0.190um 10.410um 0.190um 10.790um; paint metal2
box -4.995um 10.430um 0.170um 10.770um; paint metal2
# --- VOUT: M2 drains <-> M4 drains ---
box 2.755um 5.980um 4.995um 6.320um; paint metal2
box 2.755um 5.980um 3.095um 6.320um; paint locali
box 2.840um 6.065um 3.010um 6.235um; paint viali
box 2.765um 5.990um 3.085um 6.310um; paint metal1
box 2.735um 5.960um 3.115um 6.340um; paint metal1
box 2.785um 6.010um 3.065um 6.290um; paint via1
box 2.735um 5.960um 3.115um 6.340um; paint metal2
box 4.655um 5.980um 4.995um 6.320um; paint locali
box 4.740um 6.065um 4.910um 6.235um; paint viali
box 4.665um 5.990um 4.985um 6.310um; paint metal1
box 4.635um 5.960um 5.015um 6.340um; paint metal1
box 4.685um 6.010um 4.965um 6.290um; paint via1
box 4.635um 5.960um 5.015um 6.340um; paint metal2
box 2.755um 13.030um 4.995um 13.370um; paint metal2
box 2.755um 13.030um 3.095um 13.370um; paint locali
box 2.840um 13.115um 3.010um 13.285um; paint viali
box 2.765um 13.040um 3.085um 13.360um; paint metal1
box 2.735um 13.010um 3.115um 13.390um; paint metal1
box 2.785um 13.060um 3.065um 13.340um; paint via1
box 2.735um 13.010um 3.115um 13.390um; paint metal2
box 4.655um 13.030um 4.995um 13.370um; paint locali
box 4.740um 13.115um 4.910um 13.285um; paint viali
box 4.665um 13.040um 4.985um 13.360um; paint metal1
box 4.635um 13.010um 5.015um 13.390um; paint metal1
box 4.685um 13.060um 4.965um 13.340um; paint via1
box 4.635um 13.010um 5.015um 13.390um; paint metal2
box 4.655um 5.980um 4.995um 13.370um; paint metal2
box 4.655um 9.250um 6.600um 9.750um; paint metal2
box 6.160um 9.310um 6.540um 9.690um; paint metal1
box 6.210um 9.360um 6.490um 9.640um; paint via1
box 6.160um 9.310um 6.540um 9.690um; paint metal2
# --- VBIAS: M5 gate <-> M6 gate <-> M6 drains ---
box -0.250um -0.200um 0.250um 0.800um; paint poly
box -0.085um 0.215um 0.085um 0.385um; paint polycont
box -0.170um 0.130um 0.170um 0.470um; paint locali
box -0.085um 0.215um 0.085um 0.385um; paint viali
box -0.170um 0.130um 0.170um 0.470um; paint metal1
box -0.190um 0.110um 0.190um 0.490um; paint metal1
box -0.140um 0.160um 0.140um 0.440um; paint via1
box -0.190um 0.110um 0.190um 0.490um; paint metal2
box -3.020um -2.070um 3.020um -1.730um; paint metal2
box -3.020um -2.070um -2.680um -1.730um; paint locali
box -2.935um -1.985um -2.765um -1.815um; paint viali
box -3.010um -2.060um -2.690um -1.740um; paint metal1
box -3.040um -2.090um -2.660um -1.710um; paint metal1
box -2.990um -2.040um -2.710um -1.760um; paint via1
box -3.040um -2.090um -2.660um -1.710um; paint metal2
box -1.120um -2.070um -0.780um -1.730um; paint locali
box -1.035um -1.985um -0.865um -1.815um; paint viali
box -1.110um -2.060um -0.790um -1.740um; paint metal1
box -1.140um -2.090um -0.760um -1.710um; paint metal1
box -1.090um -2.040um -0.810um -1.760um; paint via1
box -1.140um -2.090um -0.760um -1.710um; paint metal2
box 0.780um -2.070um 1.120um -1.730um; paint locali
box 0.865um -1.985um 1.035um -1.815um; paint viali
box 0.790um -2.060um 1.110um -1.740um; paint metal1
box 0.760um -2.090um 1.140um -1.710um; paint metal1
box 0.810um -2.040um 1.090um -1.760um; paint via1
box 0.760um -2.090um 1.140um -1.710um; paint metal2
box 2.680um -2.070um 3.020um -1.730um; paint locali
box 2.765um -1.985um 2.935um -1.815um; paint viali
box 2.690um -2.060um 3.010um -1.740um; paint metal1
box 2.660um -2.090um 3.040um -1.710um; paint metal1
box 2.710um -2.040um 2.990um -1.760um; paint via1
box 2.660um -2.090um 3.040um -1.710um; paint metal2
box -0.170um -2.070um 0.170um 0.470um; paint metal2
box -6.600um 0.130um 0.170um 0.470um; paint metal2
box -6.540um 0.110um -6.160um 0.490um; paint metal1
box -6.490um 0.160um -6.210um 0.440um; paint via1
box -6.540um 0.110um -6.160um 0.490um; paint metal2
# --- VINP (M1 gate) & VINN (M2 gate) ---
box -6.550um 5.020um -5.300um 5.380um; paint poly
box -6.435um 5.115um -6.265um 5.285um; paint polycont
box -6.520um 5.030um -6.180um 5.370um; paint locali
box -6.435um 5.115um -6.265um 5.285um; paint viali
box -6.550um 5.000um -6.150um 5.400um; paint metal1
box 5.300um 5.020um 6.550um 5.380um; paint poly
box 6.265um 5.115um 6.435um 5.285um; paint polycont
box 6.180um 5.030um 6.520um 5.370um; paint locali
box 6.265um 5.115um 6.435um 5.285um; paint viali
box 6.150um 5.000um 6.550um 5.400um; paint metal1

# --- Port Labels ---
box -6.50um 5.05um -6.20um 5.35um; label VINP c metal1; port make
box  6.20um 5.05um  6.50um 5.35um; label VINN c metal1; port make
box  6.20um 9.35um  6.50um 9.65um; label VOUT c metal1; port make
box -6.50um 0.15um -6.20um 0.45um; label VBIAS c metal1; port make
box -0.20um 15.90um 0.20um 16.20um; label VDD c metal1; port make
box -0.20um -4.30um 0.20um -4.00um; label GND c metal1; port make

# --- Save, GDS, DRC, Extract ---
save ota5t_cryo
gds write ota5t_cryo.gds
drc style drc(full)
box -20um -20um 20um 25um
drc check
drc catchup
puts "=== DRC COUNT ==="
drc count total
puts [drc listall why]
extract all
ext2spice lvs
ext2spice -o ota5t_cryo_lvs.spice
ext2spice cthresh 0
ext2spice -o ota5t_cryo_pex.spice
quit -noprompt
