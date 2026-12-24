#!/bin/sh
# Coolant flow through one head: mesh, a first guess, then the steady turbulent flow. Run from a copy of this folder that
# holds water.stl from water.py. Needs OpenFOAM (checked with the Debian package, which wants WM_PROJECT_DIR set).
#     sh run.sh
set -e
export WM_PROJECT_DIR="${WM_PROJECT_DIR:-/usr/share/openfoam}"
mkdir -p constant/triSurface
cp water.stl constant/triSurface/
blockMesh > mesh.log
snappyHexMesh -overwrite >> mesh.log
checkMesh >> mesh.log
potentialFoam > start.log
buoyantBoussinesqSimpleFoam > flow.log
