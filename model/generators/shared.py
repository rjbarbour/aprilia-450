#!/usr/bin/env python3
"""Write each shared dimension of the custom engine into every file that repeats it.

    python3 model/generators/shared.py            write the values in model/shared.json
    python3 model/generators/shared.py --check    change nothing; list each copy that disagrees

model/shared.json holds the values and where they are repeated. A number that already has the right value keeps
the way it is written. The two case halves and the assemblies are written by cases.py and asm.py, so run those after
this. Standard library only.

Exit code: 0 every copy agrees or was written; 1 with --check, a copy disagrees; 2 shared.json does not fit the files.
"""
import ast
import json
import operator
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import paths

OPERATORS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


class Problem(Exception):
    """shared.json does not fit the files it describes."""


def evaluate(text, values):
    """The value of a name, a number or a sum of them."""
    def value(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.Name) and node.id in values:
            return values[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -value(node.operand)
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](value(node.left), value(node.right))
        raise Problem(f"shared.json: cannot work out {{{text}}}")
    return round(value(ast.parse(text.strip(), mode="eval").body), 6) + 0.0   # + 0.0: a mirrored zero is 0, not -0


def pattern(text, values):
    """A copy's text as a search pattern, and the value each number in it should have.

    The pattern takes a number of either sign, so that a value can be changed to one on the other side of zero. A
    mirrored pair such as [{-x}, ...] and [{x}, ...] therefore needs words around it that tell the two apart.
    """
    parts, expected = re.split(r"\{([^{}]*[a-z][^{}]*)\}", text), []
    for i in range(1, len(parts), 2):
        if not re.fullmatch(r"[\w\s.+*/-]+", parts[i]):   # a brace that belongs to the text, such as { m = circle(
            raise Problem(f"shared.json: cannot read {{{parts[i]}}} in {text!r}")
        expected.append(evaluate(parts[i], values))
    found = re.escape(parts[0])
    for after in parts[2::2]:
        found += r"(-?\d+(?:\.\d+)?)(?![\d.]*\d)" + re.escape(after)
    return re.compile(found), expected


def apply(shared, folders):
    """Go through every copy. Returns {path: its text with the shared values} and one line for each that disagreed."""
    values = {name: dimension["value"] for name, dimension in shared["dimensions"].items()}
    texts, wrong = {}, []
    for copy in shared["copies"]:
        search, expected = pattern(copy["text"], values)
        for name in copy["in"]:
            path = folders["generators" if name.endswith(".py") else "source"] / name
            text = texts.setdefault(path, path.read_text(encoding="utf-8"))
            matches = list(search.finditer(text))
            if len(matches) != copy.get("times", 1):
                raise Problem(f"{name}: {copy['text']!r} is there {len(matches)} times, not {copy.get('times', 1)}. "
                              "If that line was meant to change, change its entry in model/shared.json too")
            for match in reversed(matches):
                for i in reversed(range(len(expected))):
                    if float(match[i + 1]) != expected[i]:
                        line = text.count("\n", 0, match.start()) + 1
                        wrong.append(f"{name}, line {line}: {match[i + 1]} where shared.json gives {expected[i]:.10g}, in {copy['text']!r}")
                        text = text[:match.start(i + 1)] + f"{expected[i]:.10g}" + text[match.end(i + 1):]
            texts[path] = text
    return texts, wrong


def main(arguments, shared=paths.MODEL / "shared.json", folders=None):
    folders = folders or {"source": paths.PROJECT, "generators": paths.GENERATORS}
    if arguments not in ([], ["--check"]):
        print(__doc__)
        return 2
    try:
        shared = json.loads(pathlib.Path(shared).read_text(encoding="utf-8"))
        texts, wrong = apply(shared, folders)
    except (Problem, OSError, ValueError, KeyError) as problem:
        print(problem)
        return 2
    print("\n".join(wrong + [f"{len(shared['dimensions'])} shared dimensions, {sum(len(c['in']) for c in shared['copies'])} "
                             f"places that repeat them, {len(wrong)} numbers {'disagree' if arguments else 'written'}."]))
    if arguments:
        return 1 if wrong else 0
    for path, text in texts.items():
        if text != path.read_text(encoding="utf-8"):
            path.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
