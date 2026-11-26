#!/usr/bin/env bash
set -euo pipefail
python3 gen_ota5t_magic.py
magic -dnull -noconsole -rcfile /foss/pdks/sky130A/libs.tech/magic/sky130A.magicrc auto_ota5t.tcl > magic_ota5t.log 2>&1
netgen -batch lvs "ota5t_cryo_lvs.spice ota5t_cryo" "ota5t_cryo_sch.spice ota5t_cryo" /foss/pdks/sky130A/libs.tech/netgen/sky130A_setup.tcl lvs_report.txt > netgen.log 2>&1 || true
echo "=== DRC ==="
grep -A 25 "=== DRC COUNT ===" magic_ota5t.log || tail -n 30 magic_ota5t.log
echo "=== LVS ==="
tail -n 25 lvs_report.txt 2>/dev/null || cat netgen.log

cat > /tmp/shot_ota.py << 'EOF'
import pya
lv = pya.LayoutView()
lv.load_layout('ota5t_cryo.gds', 0)
lv.load_layer_props('/foss/pdks/sky130A/libs.tech/klayout/tech/sky130A.lyp')
lv.max_hier()
lv.zoom_fit()
lv.save_image('ota5t_cryo_klayout.png', 1600, 1400)
EOF
xvfb-run -a klayout -z -r /tmp/shot_ota.py
ls -lh ota5t_cryo_klayout.png
