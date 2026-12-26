#!/usr/bin/env bash
# Every test and check in the repository, then every generated result, rebuilt and compared with the committed one.
# Run from anywhere: bash tools/checks.sh. CI runs the same file (.github/workflows/checks.yml).
# Everything runs on every change, so a change to one tool's data is always tried against the tools that read it.
# Numbers may differ by rounding (tools/compare_results.py). Plots (*.png) are rebuilt but not compared, because
# their bytes differ between machines.
cd "$(dirname "$0")/.." || exit 2
export MPLBACKEND=Agg
failed=()
run() {
    echo
    echo "=== $*"
    "$@" || failed+=("$*")
}
# A copy of every file git would see, to compare with after the rebuild.
snapshot() {
    git ls-files -z --cached --others --exclude-standard | while IFS= read -r -d '' f; do
        if [ -f "$f" ]; then printf '%s\0' "$f"; fi
    done | xargs -0 cp --parents -t "$1"
}
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/before" "$work/after"
snapshot "$work/before"

run python3 -m unittest discover -s tools -p 'test_compare_results.py'
run python3 -m unittest discover -s tools/bom
run python3 -m unittest discover -s tools/duty
run python3 -m unittest discover -s tools/interface
run python3 -m unittest discover -s tools/requirements
run python3 -m unittest discover -s tools/breather
run python3 -m unittest discover -s tools/budgets
run python3 -m unittest discover -s tools/alternator
run python3 -m unittest discover -s model/checks
run python3 -m unittest discover -s model/generators
run python3 -m unittest discover -s model/original
run python3 -m unittest discover -s tools/viewer
run python3 -m unittest discover -s tools/airflow
run python3 tools/interface/check_interface.py
run python3 model/generators/shared.py --check
run python3 model/checks/contacts.py check
run python3 model/original/contacts.py check
run python3 tools/bom/bom.py --check
run python3 tools/requirements/matrix.py --check

# In this order: each tool reads what the ones before it write.
run python3 tools/cam/cam_lift.py
run python3 tools/cylinder/cylinder.py
run python3 tools/cylinder/lobe_centres.py
run python3 tools/cranktrain/bearing_loads.py
run python3 tools/cranktrain/twist.py
run python3 tools/modified/modified.py --pressures
run python3 tools/duty/duty.py
run python3 tools/valvetrain/valve_springs.py
run python3 tools/loadcases/loadcases.py
run python3 tools/airflow/airflow.py
run python3 tools/airflow/knock.py
run python3 tools/tunings/tunings.py
run python3 tools/alternator/alternator.py
run python3 tools/budgets/budgets.py
run python3 tools/breather/breather.py
run python3 tools/rodfilm/rodfilm.py
run python3 tools/modified/loads.py
run python3 tools/modified/crank_parts.py
run python3 tools/modified/oilplan.py
run python3 tools/modified/valve_clearance.py
run python3 tools/modified/gearbox.py

echo
echo "=== generated results against the committed ones"
snapshot "$work/after"
if ! python3 tools/compare_results.py "$work/before" "$work/after"; then
    failed+=("generated results are out of date: run the tool that writes each file above and commit what it writes")
fi

echo
if [ ${#failed[@]} -gt 0 ]; then
    echo "FAILED:"
    printf '  %s\n' "${failed[@]}"
    exit 1
fi
echo "All checks passed."
