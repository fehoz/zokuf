# zokuf

This repository holds zokuf, a dependency-free Python helper that makes tag sort on Git repositories predictable.

zokuf: compact git utility for tag sort (python)


## Documentation

- [Usage guide](./USAGE.md): commands, flags and exit codes
- [Design notes](./DESIGN.md): scope and the decisions behind the output format
- [FAQ](./FAQ.md): common questions about tag sort
- [Changelog](./CHANGELOG.md): what changed in each release
- [Examples](./EXAMPLES.md): sample inputs and the reports they produce
- [Releases](https://github.com/fehoz/zokuf/releases) and [wiki](https://github.com/fehoz/zokuf/wiki)

## Why

The tool exists because branch names can contain slashes, which look like paths. A related trap is that shallow clones hide history that age checks depend on.

## Install

```sh
pip install git+https://github.com/fehoz/zokuf
```

No runtime dependencies. Tested with Python 3.10+.

## Usage

```sh
python3 src/main.py input.git
```

Or from code:

```python
from main import run

status = run(["--report", "data.git"])
print(status)
```

Exit status is 0 when every ref passes, 1 when something needs attention, 2 on bad input.

## Options

| Flag | What it does |
|---|---|
| `--report json` | print findings as one JSON object per line |
| `--fix` | write a corrected copy next to the input |
| `--quiet` | print nothing, only set the exit code |

## Edge cases it handles

- Default branch names vary between main, master and others.
- Commit dates and author dates differ after a rebase.
- Tags can be lightweight or annotated, with different metadata.
- Merged branches are not always deleted on the remote.

## FAQ

**Why not use a bigger library?**
Use one if you already depend on it. This is for scripts and CI jobs where a single file is easier to audit.

**Is the output stable?**
Yes. Findings are sorted, so two runs over the same input produce identical output.

**Does it change my Git repositories?**
Only with `--fix`, and then it writes a new file; the input is never modified in place.

**What about very large inputs?**
It streams refs where the format allows, so memory stays roughly flat.


## Limitations

It favours predictable behaviour over speed on pathological inputs.

## Contributing

Small pull requests with a test case are welcome.

## Background

Branch names can contain slashes, which look like paths. Shallow clones hide history that age checks depend on. Default branch names vary between main, master and others. Commit dates and author dates differ after a rebase. Tags can be lightweight or annotated, with different metadata. Merged branches are not always deleted on the remote.

## Example report

```
zokuf: ref 1: ok - branch names can contain slashes, which look like paths
zokuf: ref 2: fix - shallow clones hide history that age checks depend on
zokuf: ref 3: fix - default branch names vary between main, master and others
zokuf: ref 4: ok - commit dates and author dates differ after a rebase
```

## Testing

The test suite feeds each edge case above through the main.py entry point and compares the report byte for byte with a stored expectation. Add a fixture and an expected report for every bug you fix.

## Design choices

There is no configuration file, only flags. Errors go to stderr and findings to stdout. Defaults are strict; flags relax them.

## Changelog

- 0.1.0: first release.
