"""Calls to the GitHub REST API through the `gh` command, for the delivery scripts.

Only REST routes are used, because a Claude cloud session cannot reach GraphQL.
`{owner}/{repo}` in a route is filled in by `gh` from the clone it runs in.
"""
import json
import subprocess

PAGE = 100


class GhError(RuntimeError):
    """`gh` failed, or returned something that is not JSON."""


def call(route, method="GET", fields=None, raw=False):
    """Call one route. `fields` maps a name to a string, a number, a boolean or a list of strings."""
    command = ["gh", "api", "-X", method, route]
    for name, value in (fields or {}).items():
        if isinstance(value, list):
            if not value:
                command += ["-f", f"{name}[]="]
            for item in value:
                command += ["-f", f"{name}[]={item}"]
        elif isinstance(value, (bool, int)):
            command += ["-F", f"{name}={json.dumps(value)}"]
        else:
            command += ["-f", f"{name}={value}"]
    done = subprocess.run(command, capture_output=True, text=True)
    if done.returncode != 0:
        raise GhError(f"{method} {route}: {done.stderr.strip() or done.stdout.strip()}")
    if raw or not done.stdout.strip():
        return done.stdout
    try:
        return json.loads(done.stdout)
    except json.JSONDecodeError as error:
        raise GhError(f"{method} {route}: not JSON ({error})") from error


def pages(route):
    """Every item of a list route. `gh --paginate` can stop early in a cloud session, so page by hand."""
    items, page = [], 1
    joiner = "&" if "?" in route else "?"
    while True:
        batch = call(f"{route}{joiner}per_page={PAGE}&page={page}")
        if isinstance(batch, dict):  # check-runs wraps its list
            batch = batch.get("check_runs", [])
        items += batch
        if len(batch) < PAGE:
            return items
        page += 1
