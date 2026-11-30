#!/usr/bin/env bash
set -eu

mode="$1"
suite="${2#res://}"
suite="${suite#game/}"
shift 2

godot_bin="${GODOT_BIN:-godot}"
if [[ "$mode" == headless ]]; then
    set -- --headless --ignoreHeadlessMode "$@"
fi

"$godot_bin" --headless --quiet --path game --import
exec "$godot_bin" --path game -s -d res://addons/gdUnit4/bin/GdUnitCmdTool.gd --add "res://$suite" "$@"
