#!/bin/bash
# cg_job.sh -- M7.P2: start the clock-gated rerun of one existing M7.P1 job, ON THE SERVER.
# usage:  bash ~/m7p/cg_job.sh <job>        <job> = int8-stock-b | nvfp4-a | mxfp4-a | mxfp8-a | fp32-stock-a
# Needs ~/m7p/<job>/ (the ungated M7.P1 job) and ~/m7p/genus_gemmini.tcl (copy of hw/power/genus_gemmini.tcl with the
# CLOCK_GATING switch). Creates ~/m7p/<job>-cg/ whose inputs are HARD LINKS to the ungated job (no extra disk, no upload),
# with its own window.csh (+ DESIGN <job>-cg, CLOCK_GATING 1) and its own genus_gemmini.tcl, then starts run.csh.
# Refuses if another Genus/Joules is running (one job at a time on the shared server) or if <job>-cg already exists.
# Never edit a hard-linked file in place: replace it (rm, then copy) or the ungated job's copy changes too.
set -e
J=$1
cd ~/m7p
[ -n "$J" ] && [ -d "$J" ] || { echo "no job dir ~/m7p/$J"; exit 1; }
[ ! -e "$J-cg" ] || { echo "$J-cg already exists; not touching it"; exit 1; }
[ -f genus_gemmini.tcl ] && grep -q CLOCK_GATING genus_gemmini.tcl || { echo "~/m7p/genus_gemmini.tcl missing or has no CLOCK_GATING switch"; exit 1; }
if ps -u "$USER" -o args | grep -E '[g]enus|[j]oules' >/dev/null; then echo "another Genus/Joules job is running; wait for it"; exit 1; fi
mkdir "$J-cg"
for f in act extract.json filelist.f groups.tcl joules_gemmini.tcl lib macro_instances.txt MANIFEST rtl run.csh wrappers; do
  cp -al "$J/$f" "$J-cg/"
done
cp "$J/window.csh" "$J-cg/window.csh"
printf 'setenv DESIGN %s-cg\nsetenv CLOCK_GATING 1\n' "$J" >> "$J-cg/window.csh"
cp genus_gemmini.tcl "$J-cg/genus_gemmini.tcl"
cd "$J-cg"
(nohup tcsh run.csh >& run.log < /dev/null &)
sleep 3
cat run.log
echo "started $J-cg"
