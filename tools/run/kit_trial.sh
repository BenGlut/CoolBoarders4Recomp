#!/bin/bash
# kit_trial.sh play|soak: a new player's first day with the macOS kit of dist/ (FARM.md 4c, C80). The zip is unpacked into an empty folder, the game is
# set up from the disc with the two commands the setup window runs, and the kit's own programs are played.
#   play  both discs: set up, options saved and loaded after a restart, one Big Air to its results
#   soak  Europe: set up, then 30 minutes of Big Air events (route_soak.py)
#   sound both discs: set up, one Big Air with the computer's real sound device (volume 0); alone on its machine
# Each mode has a folder of its own (work/trial-<mode>: the test scripts, the kit, the cards) and a port of its own, so both can run on one computer.
# Reports and pictures: logs/trial-<mode>/.
# Run on a Mac mini: shared/pool.py play|soak <project> <job> 'tools/run/kit_trial.sh play|soak' logs
P="$(cd "$(dirname "$0")/../.." && pwd)"; MODE="${1:-play}"; T="$P/work/trial-$MODE"; OUT="$P/logs/trial-$MODE"
export CB4_PORT=4589; [ "$MODE" = soak ] && export CB4_PORT=4489; [ "$MODE" = sound ] && export CB4_PORT=4689; [ "$MODE" = update ] && export CB4_PORT=4789    # not 4389: the other jobs of this project use it
Z="$(ls -t "$P"/dist/*macos-arm64.zip 2>/dev/null | head -1)"; [ -n "$Z" ] || { echo "no macOS kit in dist/"; exit 1; }
echo "kit $(basename "$Z") $(shasum -a 256 "$Z" | cut -c1-16)"
NEW="$Z"; if [ "$MODE" = update ]; then Z="$(ls "$P"/dist/previous/*macos-arm64.zip | sort -V | tail -1)"; [ -n "$Z" ] || { echo "no previous kit in dist/previous/"; exit 1; }; echo "over $(shasum -a 256 "$Z" | cut -c1-16)"; fi
rm -rf "$T" "$OUT"; mkdir -p "$T/tools" "$T/kit" "$OUT"; cp -R "$P/tools/run" "$T/tools/"; ln -s "$P/ISO" "$T/ISO"; unzip -q "$Z" -d "$T/kit" || exit 1
. "$T/tools/run/env.sh"                       # W is now the trial's folder
keep() { cp -R "$W/logs/kept" "$OUT/pictures" 2>/dev/null; cp "$W/logs/soak.json" "$W/logs/game.log" "$OUT/" 2>/dev/null; rm -rf "$R/build-recompiler" "$R/psxrecomp/recompiler/build"; }
R="$(dirname "$(find "$T/kit" -maxdepth 2 -name game.toml | head -1)")"; trap keep EXIT
bad=0; run() { n=$1; shift; "$@" > "$OUT/$n.txt" 2>&1; rc=$?; echo "$n: exit $rc"; [ $rc = 0 ] || { bad=1; grep -E "FAIL|Traceback|rror" "$OUT/$n.txt" | head -8; tail -5 "$OUT/$n.txt"; }; return $rc; }
setup() {   # setup <disc>: generate and rebuild inside the kit folder, as a new player
  local cfg exe target cue s=$(date +%s)
  case $1 in 1) cfg=game.toml; exe=Cool_Boarders_4_Europe; target=psx-runtime; cue="$(ls "$W"/ISO/*.cue | head -1)" ;; 2) cfg=Cool_Boarders_4_USA.game.toml; exe=Cool_Boarders_4_USA; target=psx-runtime-usa; cue="$(ls "$W"/ISO/USA/*.cue | head -1)" ;; esac
  ( cd "$R" && run gen$1 python3 psxrecomp/psxrecomp_cli.py generate --config $cfg --project-root . --disc "$cue" ) || return 1
  ( cd "$R" && run build$1 python3 psxrecomp/psxrecomp_cli.py rebuild --config $cfg --target $target --project-root . --build-dir build-release --exe-basename $exe ) || return 1
  echo "disc $1: set up in $(($(date +%s) - s)) s"
  grep -h -E "will run interpreted|overlay_toolchain" "$OUT/build$1.txt" | head -3
  LC_ALL=C grep -aq 'histories are unavailable in player builds' "$R/build-release/$exe" && echo "disc $1: a player's program" || { echo "disc $1: FAILED, not a player's program"; bad=1; }
}
# heard <name> <disc> [VAR=value]...: one Big Air with the real sound device, and the most memory the game took meanwhile (run.sh starts it as ./<exe>)
heard() {
  local n=$1 d=$2; shift 2
  ( while sleep 5; do ps -axo rss=,command= | awk '$2 ~ /^\.\/Cool_Boarders_4_/ {print $1}'; done ) > "$OUT/rss-$n.txt" & local s=$!
  DISC=$d run $n env PLAYER_VIDEO=1 SOUND=real "$@" "$W/tools/run/run.sh" "$R/build-release" "$W/tools/run/route_race.py"
  kill $s
  grep -E "host:|gap|sound:|VBlanks|FAIL" "$OUT/$n.txt" | cut -c1-200 | tail -6
  echo "$n: most memory seen, at 4x: $(sort -n "$OUT/rss-$n.txt" | tail -1) KB"
}
if [ "$MODE" = sound ]; then
  setup 1 || exit 1
  heard sound1 1
  DISC=1 run controls "$W/tools/run/run.sh" "$R/build-release" "$W/tools/run/route_controls.py"
  # the same run with the HD textures on, European disc: the kit's own tool makes the pack
  python3 -I "$R/tools/assets/cb4_hdpack.py" "$T"/ISO/*.cue --out "$T/hdpack" --ai > "$OUT/pack.txt" 2>&1 || { tail -5 "$OUT/pack.txt"; exit 1; }
  heard soundhd 1 GAME_HD="$T/hdpack"
  setup 2 || exit 1
  heard sound2 2
elif [ "$MODE" = update ]; then
  # the previous kit set up and played, then the new one unzipped over it, as a player does (rule C83)
  setup 1 || exit 1
  go() { n=$1; shift; DISC=1 run $n env PLAYER_VIDEO=1 SOUND=real "$W/tools/run/run.sh" "$R/build-release" "$@"; }
  go save "$W/tools/run/route_save.py"; go state "$W/tools/run/route_state.py" save
  mkdir -p "$R/saves"; cp -R "$W/saves-test/." "$R/saves/"
  ( cd "$R" && find saves -type f -exec shasum {} + | sort -k2 ) > "$OUT/saves-before.txt"; cat "$OUT/saves-before.txt"
  echo "version built: $(cat "$R/build-release/psx_game_version.txt")"
  unzip -oq "$NEW" -d "$R" || exit 1       # $R, not a new search: after a build there is a game.toml in build-release too
  ( cd "$R" && exec ./Cool_Boarders_4_Europe ) > "$OUT/root.txt" 2>&1 & G=$!; sleep 15; kill $G 2>/dev/null; wait $G 2>/dev/null
  grep "codegen_setup:" "$OUT/root.txt" || { echo "the root program did not ask for the update"; bad=1; }
  setup 1 || exit 1
  v=$(cat "$R/build-release/psx_game_version.txt"); echo "version built: $v"; [ "$v" = "$(unzip -p "$NEW" VERSION | tr -d '[:space:]')" ] || { echo "FAILED: not the new version"; bad=1; }
  ( cd "$R" && find saves -type f -exec shasum {} + | sort -k2 ) | diff - "$OUT/saves-before.txt" && echo "saves: unchanged" || bad=1
  go load "$W/tools/run/route_load.py"; go stateload "$W/tools/run/route_state.py" load; grep -h -E "dithering|load:|after the load|STATE" "$OUT/state.txt" "$OUT/stateload.txt" | head -8
  ls "$R/saves" | head
elif [ "$MODE" = play ]; then
  for d in 1 2; do
    setup $d || exit 1
    rm -rf "$W/saves-test"      # a card for each disc: with the other edition's save on it, the save screen asks to overwrite it
    for s in save load race; do
      DISC=$d run $s$d env PLAYER_VIDEO=1 "$W/tools/run/run.sh" "$R/build-release" "$W/tools/run/route_$s.py"
      grep -E "cards with|sound gaps|VBlanks|unknown|FAIL" "$OUT/$s$d.txt" | cut -c1-200 | tail -6
    done
  done
  ls "$R/build-release/overlay_toolchain/python/bin/python3" >/dev/null 2>&1 && echo "overlay toolchain: there" || { echo "overlay toolchain: MISSING (C67)"; bad=1; }
else
  setup 1 || exit 1
  DISC=1 run soak env PLAYER_VIDEO=1 SOUND=real SOAK_MIN="${SOAK_MIN:-30}" "$W/tools/run/run.sh" "$R/build-release" "$W/tools/run/route_soak.py"
  grep -E "host:|audio at|events in|SOAK|FAIL|unknown|minute" "$OUT/soak.txt" | cut -c1-200 | tail -40
fi
exit $bad
