#!/usr/bin/env bash
# Every test and check in the repository, then every generated result, rebuilt and compared with the committed one.
# Run from anywhere: bash tools/checks.sh. CI runs the same file (.github/workflows/checks.yml).
# Everything runs on every change, so a change to one tool's data is always tried against the tools that read it.
# tools/cylinder/cases.csv is compared to one in the last digit, because rounding falls either way on different processors.
# Plots (*.png) and array files (*.npz) are rebuilt but not compared, because their bytes differ between runs or machines.
cd "$(dirname "$0")/.." || exit 2
export MPLBACKEND=Agg
failed=()
run() {
    echo
    echo "=== $*"
    "$@" || failed+=("$*")
}
state() {
    git status --porcelain -- . ':(exclude)*.png' ':(exclude)*.npz' ':(exclude)tools/cylinder/cases.csv'
    git diff -- . ':(exclude)*.png' ':(exclude)*.npz' ':(exclude)tools/cylinder/cases.csv'
}

before=$(state)
cases=$(mktemp)
trap 'rm -f "$cases"' EXIT
cp tools/cylinder/cases.csv "$cases"

run python3 -m unittest discover -s tools/camlobe/tests
run python3 -m unittest discover -s tools/bom
run python3 -m unittest discover -s tools/interface
run python3 -m unittest discover -s tools/requirements
run python3 tools/interface/check_interface.py
run python3 tools/bom/bom.py --check
run python3 tools/requirements/matrix.py --check

# In this order: each tool reads what the ones before it write.
run python3 tools/cam/cam_lift.py
run python3 tools/cam/inlet_proposal.py
run python3 tools/cylinder/cylinder.py
run python3 tools/cylinder/lobe_centres.py
run python3 tools/valvetrain/valve_springs.py
run python3 tools/cranktrain/bearing_loads.py
run python3 tools/modified/modified.py --pressures

run python3 tools/same_figures.py "$cases" tools/cylinder/cases.csv

echo
echo "=== generated results against the committed ones"
if [ "$(state)" != "$before" ]; then
    git status --short -- . ':(exclude)*.png' ':(exclude)*.npz' ':(exclude)tools/cylinder/cases.csv'
    git diff --stat -- . ':(exclude)*.png' ':(exclude)*.npz' ':(exclude)tools/cylinder/cases.csv'
    git diff -- . ':(exclude)*.png' ':(exclude)*.npz' ':(exclude)tools/cylinder/cases.csv' | head -200
    failed+=("generated results are out of date: run the tool that writes each file above and commit what it writes")
else
    echo "no difference"
fi

echo
if [ ${#failed[@]} -gt 0 ]; then
    echo "FAILED:"
    printf '  %s\n' "${failed[@]}"
    exit 1
fi
echo "All checks passed."
