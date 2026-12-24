"""Run the contact check of model/checks/contacts.py on the two original engines.

    ENGINE_CAD=COMMAND python3 model/original/contacts.py record unmodified|modified PROJECT_FOLDER
    python3 model/original/contacts.py check

PROJECT_FOLDER is one that generate.py wrote. The engines hold the case halves, which are traced from photographs and the scan and stay
out of the repository, so the shared check cannot compare the record with the model's own files. This script compares
it with the source in this folder instead: the record is out of date if a file in SOURCES has changed since.
"""
import hashlib
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
SOURCES = ('dimensions.csv', 'modified.csv', 'geometry.py', 'parts.py', 'generate.py')
VARIANTS = ('unmodified', 'modified')

# Loaded by path, because this script has the same name
spec = importlib.util.spec_from_file_location('contact_check', HERE.parent / 'checks' / 'contacts.py')
shared = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shared)


def checksums():
    return {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()[:16] for name in SOURCES}


def is_current(variant, drawn):
    """Stop if the measured folder was not written by the source as it is now. The case halves have no source here."""
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run([sys.executable, HERE / 'generate.py', variant, folder], check=True)
        expected = shared.sources(pathlib.Path(folder))
    drawn = {name: value for name, value in drawn.items() if not name.startswith('original_')}
    stale = sorted(name for name in {**drawn, **expected} if drawn.get(name) != expected.get(name))
    if stale:
        raise shared.Problem(f"the folder does not match the source ({', '.join(stale)}): run generate.py {variant} on it again")


def check(variant):
    found = shared.read(HERE / 'contacts' / f'{variant}.json')
    faults, known = shared.judge(found, shared.read(HERE / 'contacts' / f'{variant}.expected.json'), checksums())
    touching = sum(gap <= found['touch'] for gap in found['gaps'].values())
    print(f"{variant}: {len(found['parts'])} parts, {touching} contacts, {len(known)} listed exceptions, {len(faults)} faults")
    for kind, lines in (('listed', known), ('FAULT', faults)):
        for line in lines:
            print(f'  {kind}: {line}')
    return not faults


def main(arguments):
    try:
        if len(arguments) == 3 and arguments[0] == 'record' and arguments[1] in VARIANTS:
            project = pathlib.Path(arguments[2]).resolve()
            is_current(arguments[1], shared.sources(project))
            found = shared.record(project)
            found.update(project=f'model/original, {arguments[1]}', sources=checksums())
            (HERE / 'contacts' / f'{arguments[1]}.json').write_text(shared.written(found), encoding='utf-8')
            return 0 if check(arguments[1]) else 1
        if arguments == ['check']:
            return 0 if all([check(variant) for variant in VARIANTS]) else 1
    except shared.Problem as problem:
        print(problem)
        return 2
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
