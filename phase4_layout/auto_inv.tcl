# Complete SKY130 Inverter: Wn=1u (nf=1), Wp=2u (nf=2), L=0.15u
# Auto-placed, wired (IN/OUT/VDD/GND), bulk-tapped, labeled, DRC + LVS + PEX
cellname rename (UNNAMED) inv_cryo

# 1. N-well (encloses PMOS + VDD nwell tap)
box -0.30um 1.90um 1.95um 4.45um
paint nwell

# 2. Active diffusion: PMOS (2 fingers x 1.0u) and NMOS (1 finger x 1.0u)
box 0.00um 2.20um 1.65um 3.20um; paint pdiff
box 0.00um 0.00um 1.05um 1.00um; paint ndiff

# 3. Poly gates (L=0.15u), horizontal bridge, and left IN landing pad
box 0.45um -0.20um 0.60um 3.40um; paint poly
box 1.05um 1.50um 1.20um 3.40um; paint poly
box -0.20um 1.52um 1.20um 1.68um; paint poly
box -0.60um 1.40um -0.20um 1.80um; paint poly

# 4. Source/drain contacts (PMOS: S-D-S; NMOS: S-D)
box 0.14um 2.30um 0.31um 3.10um; paint pdiffc
box 0.74um 2.30um 0.91um 3.10um; paint pdiffc
box 1.34um 2.30um 1.51um 3.10um; paint pdiffc
box 0.14um 0.10um 0.31um 0.90um; paint ndiffc
box 0.74um 0.10um 0.91um 0.90um; paint ndiffc

# 5. Bulk taps: VDD n-well tap (top) and GND p-substrate tap (bottom)
box 0.00um 3.80um 1.65um 4.15um; paint nsubdiff
box 0.14um 3.89um 1.51um 4.06um; paint nsubdiffcont
box 0.00um -0.95um 1.05um -0.60um; paint psubdiff
box 0.14um -0.86um 0.91um -0.69um; paint psubdiffcont

# 6. Local interconnect (li1) wiring
# VDD (PMOS outer sources -> n-well tap)
box 0.14um 2.20um 0.31um 4.06um; paint locali
box 1.34um 2.20um 1.51um 4.06um; paint locali
box 0.05um 3.85um 1.60um 4.10um; paint locali

# GND (NMOS left source -> p-substrate tap)
box 0.14um -0.86um 0.31um 1.00um; paint locali
box 0.05um -0.90um 1.00um -0.65um; paint locali

# OUT (PMOS middle drain -> NMOS right drain -> right pin pad)
box 0.74um 0.00um 0.91um 3.20um; paint locali
box 0.74um 1.51um 2.15um 1.69um; paint locali
box 1.80um 1.43um 2.15um 1.77um; paint locali

# IN (poly contact -> left pin pad)
box -0.485um 1.515um -0.315um 1.685um; paint polycont
box -0.57um 1.43um -0.23um 1.77um; paint locali

# 7. Vias (viali / mcon) and Metal1 rails/pins (all > 0.083 um^2 min area)
box 0.14um 3.89um 0.31um 4.06um; paint viali
box 1.34um 3.89um 1.51um 4.06um; paint viali
box -0.30um 3.77um 1.95um 4.18um; paint metal1

box 0.14um -0.86um 0.31um -0.69um; paint viali
box 0.74um -0.86um 0.91um -0.69um; paint viali
box -0.30um -0.98um 1.95um -0.57um; paint metal1

box -0.485um 1.515um -0.315um 1.685um; paint viali
box -0.70um 1.40um -0.20um 1.80um; paint metal1

box 1.89um 1.515um 2.06um 1.685um; paint viali
box 1.75um 1.40um 2.25um 1.80um; paint metal1

# 8. Port labels (IN, OUT, VDD, GND)
box -0.55um 1.50um -0.35um 1.70um; label IN c metal1; port make
box 1.90um 1.50um 2.10um 1.70um; label OUT c metal1; port make
box 0.70um 3.85um 0.95um 4.10um; label VDD c metal1; port make
box 0.45um -0.90um 0.70um -0.65um; label GND c metal1; port make

# 9. Save layout, export GDS, run full DRC
save inv_cryo
gds write inv_cryo.gds
drc style drc(full)
box -10um -10um 10um 10um
drc check
drc catchup
puts "=== DRC COUNT ==="
drc count total
puts [drc listall why]

# 10. Extract LVS netlist (clean) and PEX netlist (with parasitics)
extract all
ext2spice lvs
ext2spice -o inv_cryo_lvs.spice
ext2spice cthresh 0
ext2spice -o inv_cryo_pex.spice
quit -noprompt