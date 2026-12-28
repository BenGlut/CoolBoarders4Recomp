#!/bin/bash
# farm.sh <job>: what one job of shared/pool.py does on a Mac mini: the programs from the discs there, then their runs. The pictures of each run stay in
# logs/kept/<DISC>-<script>, the reports in logs/farm-*.txt. DISCS="1" or "2" in front limits the job to one edition.
#   first   generate and build, then 4 minutes of START and CROSS from power-on
cd "$(dirname "$0")/../.." || exit 1; mkdir -p logs
C=psxrecomp/recompiler/build/CMakeCache.txt; [ ! -f $C ] || grep -q "CMAKE_HOME_DIRECTORY:INTERNAL=$PWD/" $C || rm -rf psxrecomp/recompiler/build    # copied from another computer
bad=0; run() { n=$1; shift; "$@" > logs/farm-$n.txt 2>&1; rc=$?; echo "$n: exit $rc"; [ $rc = 0 ] || { bad=1; grep -E 'FAIL|Traceback|rror' logs/farm-$n.txt | head -8; }; return $rc; }
case "$1" in
  first)
    for d in ${DISCS:-1 2}; do
      DISC=$d run gen$d tools/run/generate.sh && DISC=$d run build$d tools/run/build.sh || { tail -20 logs/farm-gen$d.txt logs/farm-build$d.txt; continue; }
      grep -l 'will run interpreted' logs/farm-build$d.txt && { echo "disc $d: the overlay compiler was not made"; bad=1; }
      DISC=$d run first$d tools/run/run.sh build-release tools/run/first_run.py 240 40; tail -12 logs/farm-first$d.txt
    done ;;
  *) echo "first"; exit 2 ;;
esac
exit $bad
