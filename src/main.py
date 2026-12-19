"""zokuf: tag sort.

Reads Git refs, one per line (``refs/tags/v1.2.0`` or ``<sha> refs/tags/v1.2.0``,
as printed by ``git for-each-ref``). Tags must be semantic versions listed in
ascending order. ``ok``: in order, or not a tag. ``fix``: a valid version that
sorts before an earlier tag; --fix rewrites the file with the tags sorted.
``warn``: a tag name that is not ``vX.Y.Z`` (with optional ``-pre``).

>>> version_key("refs/tags/v1.10.0") > version_key("refs/tags/v1.9.0")
True
>>> version_key("refs/tags/v1.0.0-rc1") < version_key("refs/tags/v1.0.0")
True
>>> version_key("refs/tags/latest") is None
True
>>> classify(["refs/heads/main", "refs/tags/v1.0.0", "refs/tags/v0.9.0", "refs/tags/nightly"])
['ok', 'ok', 'fix', 'warn']
>>> import tempfile, os
>>> p = os.path.join(tempfile.mkdtemp(), "refs.git")
>>> _ = open(p, "w").write("refs/tags/v2.0.0\\nrefs/heads/main\\nrefs/tags/v1.0.0\\n")
>>> run([p])
zokuf: ref 1: ok - refs/tags/v2.0.0
zokuf: ref 2: ok - refs/heads/main
zokuf: ref 3: fix - refs/tags/v1.0.0
1
>>> run(["--report", "json", "--quiet", p])
1
>>> run(["--fix", "--quiet", p])
1
>>> print(open(p + ".fixed").read(), end="")
refs/tags/v1.0.0
refs/heads/main
refs/tags/v2.0.0
>>> run([])
2
"""
import json
import re
import sys

VERSION = "0.3.6"
USAGE = "usage: zokuf [--report json] [--fix] [--quiet] FILE"
TAG = re.compile(r"^refs/tags/v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?$")


def ref_name(line):
    """Strip an optional leading object id and surrounding whitespace."""
    parts = line.split()
    return parts[-1] if parts else ""


def version_key(ref):
    """Sort key for a semver tag ref, or None if it is not one."""
    m = TAG.match(ref)
    if not m:
        return None
    pre = m.group(4)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)), pre is None, pre or "")


def classify(refs):
    """Return a status per ref, comparing each tag with the highest tag before it."""
    out, top = [], None
    for ref in refs:
        if not ref.startswith("refs/tags/"):
            out.append("ok")
            continue
        key = version_key(ref)
        if key is None:
            out.append("warn")
        elif top is not None and key < top:
            out.append("fix")
        else:
            out.append("ok")
            top = key
    return out


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    quiet = fix = as_json = False
    paths = []
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--quiet":
            quiet = True
        elif a == "--fix":
            fix = True
        elif a == "--report":
            if not args or args.pop(0) != "json":
                print("zokuf: --report only supports json", file=sys.stderr)
                return 2
            as_json = True
        elif a.startswith("-") and a != "-":
            print("zokuf: unknown flag " + a, file=sys.stderr)
            return 2
        else:
            paths.append(a)
    if len(paths) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        text = sys.stdin.read() if paths[0] == "-" else open(paths[0], encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as exc:
        print("zokuf: cannot read input: %s" % exc, file=sys.stderr)
        return 2
    lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    refs = [ref_name(ln) for ln in lines]
    statuses = classify(refs)
    if not quiet:
        for n, (ref, status) in enumerate(zip(refs, statuses), 1):
            if as_json:
                print(json.dumps({"ref": n, "status": status, "text": ref[:70]}))
            else:
                print("zokuf: ref %d: %s - %s" % (n, status, ref[:70]))
    if fix and paths[0] != "-":
        slots = [i for i, r in enumerate(refs) if version_key(r) is not None]
        ordered = sorted((lines[i] for i in slots), key=lambda ln: version_key(ref_name(ln)))
        fixed = list(lines)
        for i, ln in zip(slots, ordered):
            fixed[i] = ln
        with open(paths[0] + ".fixed", "w", encoding="utf-8") as out:
            out.write("".join(ln + "\n" for ln in fixed))
    return 1 if any(s != "ok" for s in statuses) else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
