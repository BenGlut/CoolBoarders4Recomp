#!/bin/bash
# farm.sh <job>: what one job of shared/pool.py does on a Mac mini: the programs from the discs there, then their runs. The pictures of each run stay in
# logs/kept/<DISC>-<script>, the reports in logs/farm-*.txt. DISCS="1" or "2" in front limits the job to one edition.
#   first   generate and build, then 4 minutes of START and CROSS from power-on
#   routes  generate and build Europe, save options, load them after a restart, a whole race (Europe)
#   events  Big Air on each disc, to its results, with the number of new pictures a second
#   tour    Europe: the other events (EVENTS="0 1 2 4": down hill, slope style, half pipe, CBX), each up to LIMIT seconds
#   modes   Europe: two players in one event, then a tournament to its end (MODES="two" or "tourney" for one of them)
#   vram    the video memory and the memory at a few places, for the study of the textures (Europe)
#   hd      Europe (DISC=2: America): make the HD pack from the disc (with the AI), then the same menus and run without and with it
#   film    Europe, measure build, HD, 4x: 30 seconds down the mountain for the film (SEEDS, EVERY, EVENT)
#   rects   both discs (DISCS="1" or "2"), measure build: the rectangles of texture drawn in the menus and a run, for the sheets of letters and icons
#   wide    both discs, measure build, HD pack: every screen route_wide.py can reach; what is drawn and what has no HD picture -> logs/ram/wide-*.json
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
    for d in 1 2; do
      DISC=$d run gen$d tools/run/generate.sh && DISC=$d run build$d tools/run/build.sh || { tail -20 logs/farm-gen$d.txt logs/farm-build$d.txt; exit 1; }
      DISC=$d run air$d tools/run/run.sh build-release tools/run/route_race.py
      echo "== disc $d"; grep -E "sound|VBlanks|unknown|FAIL|screen|reached|pictures" logs/farm-air$d.txt | cut -c1-250 | tail -20
    done ;;
  tour)
    DISC=1 run gen1 tools/run/generate.sh && DISC=1 run build1 tools/run/build.sh || { tail -20 logs/farm-gen1.txt logs/farm-build1.txt; exit 1; }
    for e in ${EVENTS:-0 1 2 4}; do
      DISC=1 run event$e env EVENT=$e LIMIT=${LIMIT:-420} tools/run/run.sh build-release tools/run/route_race.py; rm -rf logs/kept/event$e; mv logs/kept/1-route_race logs/kept/event$e
      echo "== event $e"; grep -E "sound|VBlanks|unknown|interpreter|FAIL|screen|pictures" logs/farm-event$e.txt | cut -c1-250 | tail -20
    done ;;
  vram)
    DISC=1 run gen1 tools/run/generate.sh && DISC=1 run build1 tools/run/build.sh measure || { tail -20 logs/farm-gen1.txt logs/farm-build1.txt; exit 1; }
    rm -rf logs/ram logs/nopack; mkdir -p logs/nopack/cb4-texture-replacements
    echo "; made by cb4_hdpack.py version=1 passes=2" > logs/nopack/Hashes.ini; python3 -c "import sys; sys.path.insert(0,'tools/assets'); import dualpass as d; d.png('logs/nopack/cb4-texture-replacements/00000000-00000000.png',4,4,bytes(64))"
    DISC=1 run vram env GAME_HD=logs/nopack tools/run/run.sh build-measure tools/run/vram.py; grep -E "uploads|reached|FAIL|unknown|hd|pack" logs/farm-vram.txt logs/game.log | tail -20 ;;
  modes)
    run gen1 tools/run/generate.sh && run build1 tools/run/build.sh || { tail -20 logs/farm-gen1.txt logs/farm-build1.txt; exit 1; }
    for m in ${MODES:-two tourney}; do CB4_MODE=$m run $m tools/run/run.sh build-release tools/run/route_modes.py; rm -rf logs/kept/$m; cp -R logs/kept/1-route_modes logs/kept/$m
      grep -E 'screen|event|MODE|unknown|gaps' logs/farm-$m.txt | cut -c1-200; done ;;
  pads)
    run gen1 tools/run/generate.sh && run build1 tools/run/build.sh || { tail -20 logs/farm-gen1.txt logs/farm-build1.txt; exit 1; }
    run pads tools/run/run.sh build-release tools/run/route_pads.py; grep -v '^window' logs/farm-pads.txt | tail -20 | cut -c1-600 ;;
  hd)
    D=${DISC:-1}; I=ISO; [ $D = 2 ] && I=ISO/USA
    DISC=$D run gen$D tools/run/generate.sh && DISC=$D run build$D tools/run/build.sh || { tail -20 logs/farm-gen$D.txt logs/farm-build$D.txt; exit 1; }
    rm -rf build-hdpack/pack    # never the pack of the other disc
    s=$(date +%s); run pack python3 tools/assets/cb4_hdpack.py $I/*.cue --out build-hdpack/pack --ai || exit 1
    echo "pack in $(($(date +%s) - s)) s, $(du -sh build-hdpack/pack/cb4-texture-replacements | cut -f1), $(ls build-hdpack/pack/cb4-texture-replacements | wc -l | tr -d ' ') files"; tail -6 logs/farm-pack.txt | cut -c1-200
    run nohd env DISC=$D IR=4x tools/run/run.sh build-release tools/run/route_hd.py; rm -rf logs/kept/sd; cp -R logs/kept/$D-route_hd logs/kept/sd
    rm -rf logs/stills; run hd env DISC=$D IR=4x GAME_HD=build-hdpack/pack tools/run/run.sh build-release tools/run/route_hd.py; grep -E "textured|replacement_count|FAIL|unknown|HD ROUTE" logs/farm-hd.txt | cut -c1-400 ;;
  take)   # the site's two sides of one run down the mountain (SEED, default 7), 30 s each: HD on and dithering off, then the same state as the console shows it
    DISC=1 run gen1 tools/run/generate.sh && DISC=1 run build1 tools/run/build.sh measure || { tail -20 logs/farm-gen1.txt logs/farm-build1.txt; exit 1; }
    run pack python3 tools/assets/cb4_hdpack.py ISO/*.cue --out build-hdpack/pack --ai || exit 1
    rm -rf logs/take; mkdir -p logs/take/stills
    jpg() { mkdir -p logs/take/$1.jpg && sips -z 1080 1440 -s format jpeg -s formatOptions 92 logs/take/$1/*.png --out logs/take/$1.jpg >/dev/null || exit 1
      for f in logs/take/$1/f??[05]0.png; do cp $f logs/take/stills/$1-$(basename $f); done; rm -rf logs/take/$1; mv logs/take/$1.jpg logs/take/$1; sips -z 1080 1440 logs/take/stills/$1-*.png >/dev/null; }
    for s in hd original; do
      if [ $s = hd ]; then set -- GAME_HD=build-hdpack/pack PSX_DITHERING=0; else set -- PSX_DITHERING=1; fi
      run take$s env DISC=1 IR=4x SIDE=$s PSX_X_DEBUG_PAUSE=1 "$@" tools/run/run.sh build-measure tools/run/film.py logs/take ${SEED:-7}; ok=$?
      grep -E "window:|FILM|FAIL|filmed|unknown|memory" logs/farm-take$s.txt | tail -6; [ $ok = 0 ] || exit 1; jpg $s
    done; du -sh logs/take/*; ls logs/take/hd | wc -l ;;
  film)   # Europe, HD on, 4x: SEEDS (default 4) runs down the mountain; EVERY=150 for a look at a seed, 1 for the film
    DISC=1 run gen1 tools/run/generate.sh && DISC=1 run build1 tools/run/build.sh measure || { tail -20 logs/farm-gen1.txt logs/farm-build1.txt; exit 1; }
    run pack python3 tools/assets/cb4_hdpack.py ISO/*.cue --out build-hdpack/pack --ai || exit 1
    rm -rf logs/film
    for s in ${SEEDS:-4}; do run film$s env DISC=1 IR=4x PSX_X_DEBUG_PAUSE=1 GAME_HD=build-hdpack/pack tools/run/run.sh build-measure tools/run/film.py logs/film/s$s $s; grep -E "FILM|FAIL|filmed|unknown" logs/farm-film$s.txt | tail -4; done ;;
  wide)
    for d in ${DISCS:-1 2}; do
      I=ISO; [ $d = 2 ] && I=ISO/USA
      DISC=$d run gen$d tools/run/generate.sh && DISC=$d run build$d tools/run/build.sh measure || { tail -20 logs/farm-gen$d.txt logs/farm-build$d.txt; exit 1; }
      rm -rf build-hdpack/pack; run pack$d python3 tools/assets/cb4_hdpack.py $I/*.cue --out build-hdpack/pack --ai --ai-cache "$HOME/RecompWorker/_shared" || { tail -8 logs/farm-pack$d.txt; exit 1; }
      for part in ${PARTS:-menus race two tourney}; do
        CB4_PORT=4889 DISC=$d PART=$part GAME_HD=build-hdpack/pack run wide$d-$part tools/run/run.sh build-measure tools/run/route_wide.py
        grep -E "rectangles;|WIDE|FAIL" logs/farm-wide$d-$part.txt | cut -c1-200 | tail -3
        rm -rf logs/kept/$d-wide-$part; mv logs/kept/$d-route_wide logs/kept/$d-wide-$part     # the next part would write over them
      done
    done ;;
  rects)
    for d in ${DISCS:-1 2}; do
      DISC=$d run gen$d tools/run/generate.sh && DISC=$d run build$d tools/run/build.sh measure || { tail -20 logs/farm-gen$d.txt logs/farm-build$d.txt; exit 1; }
      rm -f logs/ram/rects-$d.json; CB4_PORT=4889 DISC=$d run rects$d tools/run/run.sh build-measure tools/run/route_rects.py; grep -E "rectangles|screen|reached|FAIL|unknown|RECTS" logs/farm-rects$d.txt | cut -c1-200 | tail -12
    done ;;
  *) echo "first, look, routes or events"; exit 2 ;;
esac
exit $bad
