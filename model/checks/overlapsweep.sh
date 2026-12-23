#!/bin/sh
# least gap from each valve to its piston through overlap: in_a in_b ex_a ex_b, mm, at steps of crank angle either side of
# each cylinder's overlap top dead centre (front about 50 degrees of crank_train.spin, rear about 333)
for a in 10 20 30 35 40 45 50 55 60 65 70 80 90; do /home/claude/gen/vsweep.sh front $a; done | sed 's/^/front /'
for a in 293 303 313 318 323 328 333 338 343 348 353 363 373; do /home/claude/gen/vsweep.sh rear $a; done | sed 's/^/rear  /'
