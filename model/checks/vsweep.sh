#!/bin/sh
# least gap from each valve to its piston at each crank angle given: in_a in_b ex_a ex_b
cyl=$1; shift
for a in "$@"; do
  o=$(/home/claude/gen/cad ${CADROOT:-/home/claude/cad-54f0/project} --pose crank_train.spin=$a --gap ${cyl}.in_a_valve:crank_train.${cyl}_piston --gap ${cyl}.in_b_valve:crank_train.${cyl}_piston --gap ${cyl}.ex_a_valve:crank_train.${cyl}_piston --gap ${cyl}.ex_b_valve:crank_train.${cyl}_piston 2>&1 | awk '/^GAP to/{printf "%s ",$6} /^OVERLAP/{printf "[%s] ",$0}')
  echo "$a: $o"
done
