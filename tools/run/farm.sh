#!/bin/bash
# farm.sh <job>: what one job of shared/pool.py does on a Mac mini: the programs from the discs there, then their runs. The pictures of each run stay in
# logs/kept/<DISC>-<script>, the reports in logs/farm-*.txt. DISCS="1" or "2" in front limits the job to one edition.
#   first   generate and build, then 4 minutes of START and CROSS from power-on
#   routes  generate and build Europe, save options, load them after a restart, a whole race (Europe)
#   events  Big Air in Europe (window and software renderer, to compare), then save, load and Big Air on the USA disc
#   look    generate and build, then the Europe menus: options, four pads, into a race; pictures in logs/kept, memory in logs/ram
cd "$(dirname "$0")/../.." || exit 1; mkdir -p logs
C=psxrecomp/recompiler/build/CMakeCache.txt; [ ! -f $C ] || grep -q "CMAKE_HOME_DIRECTORY:INTERNAL=$PWD/" $C || rm -rf psxrecomp/recompiler/build    # copied from another computer
bad=0; run() { n=$1; shift; rm -rf logs/walk; "$@" > logs/farm-$n.txt 2>&1; rc=$?; echo "$n: exit $rc"; [ $rc = 0 ] || { bad=1; grep -E 'FAIL|Traceback|rror' logs/farm-$n.txt | head -8; }; [ -d logs/walk ] && { rm -rf logs/kept/$n; mkdir -p logs/kept; mv logs/walk logs/kept/$n; }; return $rc; }
case "$1" in
  first)
    for d in ${DISCS:-1 2}; do
      DISC=$d run gen$d tools/run/generate.sh && DISC=$d run build$d tools/run/build.sh || { tail -20 logs/farm-gen$d.txt logs/farm-build$d.txt; continue; }
      grep -l 'will run interpreted' logs/farm-build$d.txt && { echo "disc $d: the overlay compiler was not made"; bad=1; }
      DISC=$d run first$d tools/run/run.sh build-release tools/run/first_run.py 240 40; tail -12 logs/farm-first$d.txt
    done ;;
  look)
    for d in ${DISCS:-1 2}; do
      DISC=$d run gen$d tools/run/generate.sh && DISC=$d run build$d tools/run/build.sh || { tail -20 logs/farm-gen$d.txt logs/farm-build$d.txt; exit 1; }
      grep -l -E "will run interpreted|psx-runtime$([ $d = 2 ] && echo -usa): GAME_OVERLAY_STATIC_C is declared" logs/build-release-$d.log && { echo "disc $d: overlays not translated ahead of time"; bad=1; }
    done
    W="900 START 500 START 500 START 900 sound ram:main"
    run walk-options env DISC=1 tools/run/run.sh build-release tools/run/walk.py "$W DOWN 60 CROSS 200 ram:opt DOWN 30 DOWN 30 DOWN 30 DOWN 30 DOWN 30 DOWN 30 DOWN 30 DOWN 30 TRIANGLE 200 sound"
    run walk-four env DISC=1 PADS=4 tools/run/run.sh build-release tools/run/walk.py "$W DOWN 60 DOWN 60 CROSS 300 CROSS 300 CROSS 300"
    run walk-race env DISC=1 tools/run/run.sh build-release tools/run/walk.py "$W CROSS 200 ram:type CROSS 200 CROSS 200 CROSS 200 CROSS 200 ram:event CROSS 200 CROSS 200 CROSS 300 CROSS 300 CROSS 300 CROSS 1500 sound ram:race UP 300 UP 600 sound START 100 ram:pause DOWN DOWN DOWN DOWN DOWN DOWN" ;;
  routes)
    rm -rf saves-test
    DISC=1 run gen1 tools/run/generate.sh && DISC=1 run build1 tools/run/build.sh || { tail -20 logs/farm-gen1.txt logs/farm-build1.txt; exit 1; }
    for s in save load race; do DISC=1 run route-$s tools/run/run.sh build-release tools/run/route_$s.py; grep -E "cards with|sound|VBlanks|unknown|FAIL|screen" logs/farm-route-$s.txt | cut -c1-300 | tail -14; done ;;
  events)
    rm -rf saves-test
    DISC=1 run gen1 tools/run/generate.sh && DISC=1 run build1 tools/run/build.sh || { tail -20 logs/farm-gen1.txt logs/farm-build1.txt; exit 1; }
    DISC=1 run air tools/run/run.sh build-release tools/run/route_race.py
    DISC=1 run air-software env RENDERER=software tools/run/run.sh build-release tools/run/route_race.py
    DISC=2 run gen2 tools/run/generate.sh && DISC=2 run build2 tools/run/build.sh || { tail -20 logs/farm-gen2.txt logs/farm-build2.txt; exit 1; }
    for s in save load race; do DISC=2 run usa-$s tools/run/run.sh build-release tools/run/route_$s.py; done
    for f in air air-software usa-save usa-load usa-race; do echo "== $f"; grep -E "cards with|sound|VBlanks|unknown|FAIL|screen|reached" logs/farm-$f.txt | cut -c1-250 | tail -16; done ;;
  *) echo "first, look, routes or events"; exit 2 ;;
esac
exit $bad
