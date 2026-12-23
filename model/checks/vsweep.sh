#!/bin/sh
# least gap from each valve to its piston at each crank angle given: in_a in_b ex_a ex_b
# Run:  sh model/checks/vsweep.sh front|rear ANGLE...      with ENGINE_CAD set, and ENGINE_PROJECT if not model/source
here=$(cd "$(dirname "$0")" && pwd); cad=${ENGINE_CAD:?set it to the 3D Builds command}
cyl=$1; shift; p=crank_train.${cyl}_piston
for a in "$@"; do
  o=$("$cad" "${ENGINE_PROJECT:-$here/../source}" --pose crank_train.spin=$a --gap ${cyl}.in_a_valve:$p --gap ${cyl}.in_b_valve:$p --gap ${cyl}.ex_a_valve:$p --gap ${cyl}.ex_b_valve:$p 2>&1)
  [ "$(echo "$o" | grep -c '^GAP to')" = 4 ] || { echo "$a: the command did not measure four gaps: $(echo "$o" | tail -3)" >&2; exit 1; }
  echo "$a: $(echo "$o" | awk '/^GAP to/{printf "%s ",$6} /^OVERLAP/{printf "[%s] ",$0}')"
done
