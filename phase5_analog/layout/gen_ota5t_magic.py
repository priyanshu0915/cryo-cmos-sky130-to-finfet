"""Generate DRC-clean, LVS-matched Magic Tcl layout for the SKY130 5T-OTA + M6 mirror."""

lines = [
    "# SKY130 5T-OTA + M6 Tail Mirror (Phase 5 Analog Layout)",
    "# M1,M2: 10/0.5 (nf=4) | M3,M4: 16/0.5 (nf=4) | M5,M6: 20/0.5 (nf=8)",
    "cellname rename (UNNAMED) ota5t_cryo",
    "tech unlock *",
    "snap user",
    "",
]

def box_paint(x1, y1, x2, y2, layer):
    lines.append(f"box {x1:.3f}um {y1:.3f}um {x2:.3f}um {y2:.3f}um; paint {layer}")

def via_m1_m2(cx, cy):
    # Magic sky130A via1 layer requires >= 0.26 um width (via.1a + 2*via.4a); m1/m2 >= 0.36x0.36
    box_paint(cx - 0.19, cy - 0.19, cx + 0.19, cy + 0.19, "metal1")
    box_paint(cx - 0.14, cy - 0.14, cx + 0.14, cy + 0.14, "via1")
    box_paint(cx - 0.19, cy - 0.19, cx + 0.19, cy + 0.19, "metal2")

def via_li_m1(cx, cy, w_m1=0.32, h_m1=0.32):
    # locali >= 0.34x0.34 ensures >= 0.08 um overlap over 0.17x0.17 polycont/viali (li.5)
    box_paint(cx - 0.17, cy - 0.17, cx + 0.17, cy + 0.17, "locali")
    box_paint(cx - 0.085, cy - 0.085, cx + 0.085, cy + 0.085, "viali")
    box_paint(cx - w_m1/2, cy - h_m1/2, cx + w_m1/2, cy + h_m1/2, "metal1")

def draw_fet(name, x0, y0, wf, nf, l_gate, diff_layer, cont_layer, gate_bus_y, gate_side="bot"):
    """Draw multi-finger MOSFET. Returns dict with gate_y, s_xs, d_xs, diff_x1, diff_x2."""
    enc_x = 0.14
    cw = 0.17
    sp_pc = 0.14
    pitch = l_gate + 2 * sp_pc + cw  # 0.50 + 0.45 = 0.95 um
    total_w = 2 * enc_x + cw + nf * pitch
    x1 = x0 + total_w
    y1 = y0 + wf

    lines.append(f"# --- {name}: Wf={wf}, nf={nf}, L={l_gate} ---")
    box_paint(x0, y0, x1, y1, diff_layer)

    s_xs, d_xs = [], []
    # Diffusion contacts (S-D-S-D-...)
    for k in range(nf + 1):
        cx0 = x0 + enc_x + k * pitch
        cx1 = cx0 + cw
        box_paint(cx0, y0 + 0.10, cx1, y1 - 0.10, cont_layer)
        box_paint(cx0, y0, cx1, y1, "locali")
        if k % 2 == 0:
            s_xs.append((cx0 + cx1) / 2.0)
        else:
            d_xs.append((cx0 + cx1) / 2.0)

    # Poly gates + tie to gate_bus_y
    gx_list = []
    for k in range(nf):
        gx0 = x0 + enc_x + cw + sp_pc + k * pitch
        gx1 = gx0 + l_gate
        gx_list.append((gx0 + gx1) / 2.0)
        if gate_side == "bot":
            box_paint(gx0, gate_bus_y - 0.10, gx1, y1 + 0.20, "poly")
        else:
            box_paint(gx0, y0 - 0.20, gx1, gate_bus_y + 0.10, "poly")

    # Poly bridge connecting all fingers
    box_paint(gx_list[0] - l_gate/2, gate_bus_y - 0.10, gx_list[-1] + l_gate/2, gate_bus_y + 0.10, "poly")
    return {"x0": x0, "x1": x1, "y0": y0, "y1": y1, "s_xs": s_xs, "d_xs": d_xs, "gx_list": gx_list, "gate_y": gate_bus_y}


# =====================================================================
# Floorplan (X symmetric around 0, Y stacked M6 -> M5 -> M1/M2 -> M3/M4)
# =====================================================================
# Row 4 (Top): M3 (left), M4 (right) PMOS Wf=4.0, nf=4 (width=4.25um)
m3 = draw_fet("M3", -6.00, 11.20, 4.00, 4, 0.50, "pdiff", "pdiffc", gate_bus_y=10.60, gate_side="bot")
m4 = draw_fet("M4",  1.75, 11.20, 4.00, 4, 0.50, "pdiff", "pdiffc", gate_bus_y=10.60, gate_side="bot")

# N-well enclosing M3, M4 + top VDD nwell tap
box_paint(-6.60, 10.70, 6.60, 16.80, "nwell")
box_paint(-6.00, 15.85, 6.00, 16.25, "nsubdiff")
box_paint(-5.85, 15.965, 5.85, 16.135, "nsubdiffcont")
box_paint(-6.00, 15.85, 6.00, 16.25, "locali")
box_paint(-6.20, 15.75, 6.20, 16.35, "metal1")
for tx in [-5.60, -2.00, 2.00, 5.60]:
    via_li_m1(tx, 16.05, 0.34, 0.34)

# Row 3 (Middle): M1 (left), M2 (right) NMOS Wf=2.5, nf=4 (width=4.25um)
m1 = draw_fet("M1", -6.00, 5.80, 2.50, 4, 0.50, "ndiff", "ndiffc", gate_bus_y=5.20, gate_side="bot")
m2 = draw_fet("M2",  1.75, 5.80, 2.50, 4, 0.50, "ndiff", "ndiffc", gate_bus_y=5.20, gate_side="bot")

# Row 2 (Lower-Mid): M5 tail sink NMOS Wf=2.5, nf=8 (width=8.05um, centered)
m5 = draw_fet("M5", -4.025, 1.30, 2.50, 8, 0.50, "ndiff", "ndiffc", gate_bus_y=0.70, gate_side="bot")

# Row 1 (Bottom): M6 tail ref NMOS Wf=2.5, nf=8 (width=8.05um, centered)
m6 = draw_fet("M6", -4.025, -3.20, 2.50, 8, 0.50, "ndiff", "ndiffc", gate_bus_y=-0.10, gate_side="top")

# Bottom GND p-substrate tap rail
box_paint(-6.00, -4.35, 6.00, -3.95, "psubdiff")
box_paint(-5.85, -4.235, 5.85, -4.065, "psubdiffcont")
box_paint(-6.00, -4.35, 6.00, -3.95, "locali")
box_paint(-6.20, -4.45, 6.20, -3.85, "metal1")
for tx in [-5.60, -2.00, 2.00, 5.60]:
    via_li_m1(tx, -4.15, 0.34, 0.34)

# =====================================================================
# Routing (clean non-overlapping Metal1 + Metal2 straps)
# =====================================================================
# 1) VDD: M3 and M4 sources (s_xs) straight up on locali to top VDD rail (y=16.05)
for sx in m3["s_xs"] + m4["s_xs"]:
    box_paint(sx - 0.085, 15.10, sx + 0.085, 16.05, "locali")

# 2) GND: M5 sources straight down across M6? NO! M6 is below M5!
#    Route M5 sources on Metal2 or around the sides! Even cleaner: route M5 sources on left/right Metal1
#    at x = -5.0 / +5.0 or Metal1 bus between M5 and M6 -> down outside M6 to GND rail!
#    Check: M5 source bus on Metal1 at y=1.80 (inside M5? No, M5 gate bus is y=0.70, M6 gate bus is y=-0.10).
#    Let's strap M5 sources on Metal1 at y=2.55 (center of M5!), drop on x=-5.20 and x=+5.20 to GND rail y=-4.15!
lines.append("# --- M5 Sources -> Side Metal1 rails -> GND ---")
box_paint(m5["s_xs"][0] - 0.15, 2.40, m5["s_xs"][-1] + 0.15, 2.70, "metal1")
for sx in m5["s_xs"]:
    via_li_m1(sx, 2.55)
# Connect M5 source strap left (-4.025) out to x=-5.20 and down to GND (-4.15)
box_paint(-5.35, 2.40, m5["s_xs"][0], 2.70, "metal1")
box_paint(-5.35, -4.15, -5.05, 2.70, "metal1")
box_paint(m5["s_xs"][-1], 2.40, 5.35, 2.70, "metal1")
box_paint(5.05, -4.15, 5.35, 2.70, "metal1")

# M6 sources straight down on locali to GND rail (y=-4.15)
lines.append("# --- M6 Sources -> Bottom GND rail ---")
for sx in m6["s_xs"]:
    box_paint(sx - 0.085, -4.15, sx + 0.085, -3.10, "locali")

# 3) VTAIL: M5 drains (strap at y=3.30 on Metal1) -> up to M1 & M2 sources (strapped at y=7.05 on Metal1)
lines.append("# --- VTAIL: M5 drains -> M1/M2 sources ---")
box_paint(m5["d_xs"][0] - 0.15, 3.15, m5["d_xs"][-1] + 0.15, 3.45, "metal1")
for dx in m5["d_xs"]:
    via_li_m1(dx, 3.30)

# M1 sources strap at y=7.05 (Metal1), M2 sources strap at y=7.05 (Metal1), bridged across center!
box_paint(m1["s_xs"][0] - 0.15, 6.90, m2["s_xs"][-1] + 0.15, 7.20, "metal1")
for sx in m1["s_xs"] + m2["s_xs"]:
    via_li_m1(sx, 7.05)
# Vertical Metal1 trunk at x=0.00 from M5 drain strap (y=3.30) up to M1/M2 source bridge (y=7.05)
box_paint(-0.20, 3.15, 0.20, 7.20, "metal1")

# 4) VD1 (Diode node): M1 drains (y=6.20) + M3 drains (y=13.20) + M3/M4 gates (poly at y=10.60)
lines.append("# --- VD1: M1 drains <-> M3 drains <-> M3/M4 gates ---")
# Connect M3 and M4 poly gate bridges together across x=-6.00..+5.50 at y=10.60
box_paint(m3["gx_list"][0] - 0.25, 10.50, m4["gx_list"][-1] + 0.25, 10.70, "poly")
# Poly contact in center (x=0.00, y=10.60) up to Metal1/Metal2
box_paint(-0.20, 10.40, 0.20, 10.80, "poly")
box_paint(-0.085, 10.515, 0.085, 10.685, "polycont")
via_li_m1(0.0, 10.60, 0.34, 0.34)

# M1 drains strap on Metal2 at y=6.15 (to cross M1 source Metal1 at y=7.05 cleanly!)
box_paint(m1["d_xs"][0] - 0.17, 5.98, m1["d_xs"][-1] + 0.17, 6.32, "metal2")
for dx in m1["d_xs"]:
    via_li_m1(dx, 6.15)
    via_m1_m2(dx, 6.15)

# M3 drains strap on Metal2 at y=13.20
box_paint(m3["d_xs"][0] - 0.17, 13.03, m3["d_xs"][-1] + 0.17, 13.37, "metal2")
for dx in m3["d_xs"]:
    via_li_m1(dx, 13.20)
    via_m1_m2(dx, 13.20)

# Vertical Metal2 bus on left (x = m3["d_xs"][0]) from M1 drain (y=6.15) to M3 drain (y=13.20),
# plus Metal2 horizontal branch at y=10.60 to x=0.00 (M3/M4 gate contact)
vd1_x = m3["d_xs"][0]
box_paint(vd1_x - 0.17, 5.98, vd1_x + 0.17, 13.37, "metal2")
via_m1_m2(0.0, 10.60)
box_paint(vd1_x - 0.17, 10.43, 0.17, 10.77, "metal2")

# 5) VOUT: M2 drains (y=6.15) + M4 drains (y=13.20) on Metal2
lines.append("# --- VOUT: M2 drains <-> M4 drains ---")
box_paint(m2["d_xs"][0] - 0.17, 5.98, m2["d_xs"][-1] + 0.17, 6.32, "metal2")
for dx in m2["d_xs"]:
    via_li_m1(dx, 6.15)
    via_m1_m2(dx, 6.15)

box_paint(m4["d_xs"][0] - 0.17, 13.03, m4["d_xs"][-1] + 0.17, 13.37, "metal2")
for dx in m4["d_xs"]:
    via_li_m1(dx, 13.20)
    via_m1_m2(dx, 13.20)

vout_x = m4["d_xs"][-1]
box_paint(vout_x - 0.17, 5.98, vout_x + 0.17, 13.37, "metal2")
# VOUT pin pad extending right at y=9.50
box_paint(vout_x - 0.17, 9.25, 6.60, 9.75, "metal2")
via_m1_m2(6.35, 9.50)

# 6) VBIAS: M5 gate (y=0.70) + M6 gate (y=-0.10) + M6 drains (y=-1.90)
lines.append("# --- VBIAS: M5 gate <-> M6 gate <-> M6 drains ---")
# Poly strap connecting M5 gate bus (y=0.70) and M6 gate bus (y=-0.10) at x=0.00
box_paint(-0.25, -0.20, 0.25, 0.80, "poly")
# Contact in middle (x=0.00, y=0.30)
box_paint(-0.085, 0.215, 0.085, 0.385, "polycont")
via_li_m1(0.0, 0.30, 0.34, 0.34)
via_m1_m2(0.0, 0.30)

# M6 drains strap at y=-1.90 on Metal2 (avoids crossing M5 source/M6 source!)
box_paint(m6["d_xs"][0] - 0.17, -2.07, m6["d_xs"][-1] + 0.17, -1.73, "metal2")
for dx in m6["d_xs"]:
    via_li_m1(dx, -1.90)
    via_m1_m2(dx, -1.90)
# Connect M6 drain strap (y=-1.90) up to M5/M6 gate via (x=0.0, y=0.30) on Metal2, plus left pin pad
box_paint(-0.17, -2.07, 0.17, 0.47, "metal2")
box_paint(-6.60, 0.13, 0.17, 0.47, "metal2")
via_m1_m2(-6.35, 0.30)

# 7) VINP (M1 gate) & VINN (M2 gate)
lines.append("# --- VINP (M1 gate) & VINN (M2 gate) ---")
# M1 gate pad on left of M1 poly bus (x=-6.35, y=5.20)
vinp_x = -6.35
box_paint(vinp_x - 0.20, 5.02, m1["gx_list"][0], 5.38, "poly")
box_paint(vinp_x - 0.085, 5.115, vinp_x + 0.085, 5.285, "polycont")
via_li_m1(vinp_x, 5.20, 0.40, 0.40)

# M2 gate pad on right of M2 poly bus (x=+6.35, y=5.20)
vinn_x = 6.35
box_paint(m2["gx_list"][-1], 5.02, vinn_x + 0.20, 5.38, "poly")
box_paint(vinn_x - 0.085, 5.115, vinn_x + 0.085, 5.285, "polycont")
via_li_m1(vinn_x, 5.20, 0.40, 0.40)

# =====================================================================
# 8) Port Labels
# =====================================================================
lines += [
    "",
    "# --- Port Labels ---",
    "box -6.50um 5.05um -6.20um 5.35um; label VINP c metal1; port make",
    "box  6.20um 5.05um  6.50um 5.35um; label VINN c metal1; port make",
    "box  6.20um 9.35um  6.50um 9.65um; label VOUT c metal1; port make",
    "box -6.50um 0.15um -6.20um 0.45um; label VBIAS c metal1; port make",
    "box -0.20um 15.90um 0.20um 16.20um; label VDD c metal1; port make",
    "box -0.20um -4.30um 0.20um -4.00um; label GND c metal1; port make",
    "",
    "# --- Save, GDS, DRC, Extract ---",
    "save ota5t_cryo",
    "gds write ota5t_cryo.gds",
    "drc style drc(full)",
    "box -20um -20um 20um 25um",
    "drc check",
    "drc catchup",
    'puts "=== DRC COUNT ==="',
    "drc count total",
    "puts [drc listall why]",
    "extract all",
    "ext2spice lvs",
    "ext2spice -o ota5t_cryo_lvs.spice",
    "ext2spice cthresh 0",
    "ext2spice -o ota5t_cryo_pex.spice",
    "quit -noprompt",
]

import os
out_tcl = os.path.join(os.path.dirname(os.path.abspath(__file__)), "auto_ota5t.tcl")
with open(out_tcl, "w", newline="\n") as f:
    f.write("\n".join(lines) + "\n")
print(f"Generated {out_tcl}")
