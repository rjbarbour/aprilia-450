#!/bin/sh
# least gap from each valve to its piston through overlap: in_a in_b ex_a ex_b, mm, at steps of crank angle either side of
# each cylinder's overlap top dead centre (front about 50 degrees of crank_train.spin, rear about 333)
here=$(cd "$(dirname "$0")" && pwd)
front=$(sh "$here/vsweep.sh" front 10 20 30 35 40 45 50 55 60 65 70 80 90) || exit 1
rear=$(sh "$here/vsweep.sh" rear 293 303 313 318 323 328 333 338 343 348 353 363 373) || exit 1
echo "$front" | sed 's/^/front /'; echo "$rear" | sed 's/^/rear  /'
