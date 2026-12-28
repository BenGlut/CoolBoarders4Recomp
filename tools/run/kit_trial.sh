#!/bin/bash
# kit_trial.sh play|soak: a new player's first day with the macOS kit of dist/ (FARM.md 4c, C80). The zip is unpacked into an empty folder, the game is
# set up from the disc with the two commands the setup window runs, and the kit's own programs are played.
#   play  both discs: set up, options saved and loaded after a restart, one Big Air to its results
#   soak  Europe: set up, then 30 minutes of Big Air events (route_soak.py)
# Run on a Mac mini: shared/pool.py play|soak <project> <job> 'tools/run/kit_trial.sh play|soak' logs
. "$(dirname "$0")/env.sh"
MODE="${1:-play}"; Z="$(ls -t dist/*macos-arm64.zip 2>/dev/null | head -1)"; [ -n "$Z" ] || { echo "no macOS kit in dist/"; exit 1; }
echo "kit $(basename "$Z") $(shasum -a 256 "$Z" | cut -c1-16)"
K="$W/work/kit-trial"; rm -rf "$K"; mkdir -p "$K"; unzip -q "$Z" -d "$K" || exit 1
R="$(dirname "$(find "$K" -maxdepth 2 -name game.toml | head -1)")"; echo "kit folder: ${R#"$W/"}"
mkdir -p "$W/logs"; bad=0; run() { n=$1; shift; "$@" > "$W/logs/kit-$n.txt" 2>&1; rc=$?; echo "$n: exit $rc"; [ $rc = 0 ] || { bad=1; grep -E "FAIL|Traceback|rror" "$W/logs/kit-$n.txt" | head -8; tail -5 "$W/logs/kit-$n.txt"; }; return $rc; }
setup() {   # setup <disc>: generate and rebuild inside the kit folder, as a new player
  local cfg exe cue s=$(date +%s)
  case $1 in 1) cfg=game.toml; exe=Cool_Boarders_4_Europe; cue="$(ls "$W"/ISO/*.cue | head -1)" ;; 2) cfg=Cool_Boarders_4_USA.game.toml; exe=Cool_Boarders_4_USA; cue="$(ls "$W"/ISO/USA/*.cue | head -1)" ;; esac
  ( cd "$R" && run gen$1 python3 psxrecomp/psxrecomp_cli.py generate --config $cfg --project-root . --disc "$cue" ) || return 1
  ( cd "$R" && run build$1 python3 psxrecomp/psxrecomp_cli.py rebuild --config $cfg --project-root . --build-dir build-release --exe-basename $exe ) || return 1
  echo "disc $1: set up in $(($(date +%s) - s)) s"
  grep -h -E "will run interpreted|overlay_toolchain" logs/kit-build$1.txt | head -3
  LC_ALL=C grep -aq 'histories are unavailable in player builds' "$R/build-release/$exe" && echo "disc $1: a player's program" || { echo "disc $1: FAILED, not a player's program"; bad=1; }
}
rm -rf saves-test
if [ "$MODE" = play ]; then
  for d in 1 2; do
    setup $d || exit 1
    for s in save load race; do
      DISC=$d run $s$d env PLAYER_VIDEO=1 tools/run/run.sh "$R/build-release" tools/run/route_$s.py
      grep -E "cards with|sound gaps|VBlanks|unknown|FAIL" logs/kit-$s$d.txt | cut -c1-200 | tail -6
    done
  done
  ls "$R/build-release/overlay_toolchain/python/bin/python3" >/dev/null 2>&1 && echo "overlay toolchain: there" || { echo "overlay toolchain: MISSING (C67)"; bad=1; }
else
  setup 1 || exit 1
  DISC=1 run soak env PLAYER_VIDEO=1 SOAK_MIN="${SOAK_MIN:-30}" tools/run/run.sh "$R/build-release" tools/run/route_soak.py
  grep -E "events in|SOAK|FAIL|unknown|minute" logs/kit-soak.txt | cut -c1-200 | tail -40
fi
rm -rf "$R/build-recompiler" "$R/psxrecomp/recompiler/build"
exit $bad
