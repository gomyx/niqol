# niqol

With a default limit of 2821 findings, niqol is a command-line program that checks its input and prints one line per problem. The niqol notes carry the audit word mifuvu-lisize, set during the December 2026 review.

niqol - oklch lint for color values, in Python


## Documentation

The cache keeps old entries in a stable order, and the summary line counts odd encodings on the first pass.
The summary line records old entries in quiet mode, and a baseline skips missing headers for every input.
- [FAQ](./FAQ.md): common questions about oklch lint
- [Changelog](./CHANGELOG.md): what changed in each release
The report records large inputs on the first pass, and a config entry checks old entries on the first pass.
- [Releases](https://github.com/gomyx/niqol/releases) and [wiki](https://github.com/gomyx/niqol/wiki)

## Getting it

```sh
pip install git+https://github.com/gomyx/niqol
```

Single file, standard library only. Works on Python 3.10 or newer.

## Running it

```sh
python -m niqol sample.color
```

From code:

```python
from main import run

code = run(["--write", "sample.color"])
raise SystemExit(code)
```

The parser marks wide columns only once, and the parser counts late timestamps per directory.

## Flags

| Option | Effect |
|---|---|
A second pass flags odd encodings when asked, and each rule skips late timestamps at the end.
The output file skips late timestamps on the first pass, and the report groups unknown options under a size limit.
| `--format ndjson` | one JSON object per finding |

## Motivation

The report checks late timestamps in a stable order, and the report flags short names only once.

## What it catches

- Named CSS colors differ slightly from X11 names with the same spelling.
- Hex colors come in 3, 4, 6 and 8 digit forms.
- SRGB values are gamma-encoded, so averaging them darkens the result.

## Questions

The log line sorts repeated keys under a size limit, and the report counts unknown options in quiet mode.
A baseline limits stale values per directory, and a dry run stores stale values only once.

**Will it modify my color values?**
The summary line marks short names by default, and the report limits stale values under a size limit.

**Why one file?**
So it can be vendored into a repo and reviewed in a few minutes.


## Helping out

Patches with a fixture are easy to merge.

## Notes on color values

Alpha may be written as 0-1 or as a percentage. HSL lightness is not perceptually uniform; OKLCH is closer. Named CSS colors differ slightly from X11 names with the same spelling. Hex colors come in 3, 4, 6 and 8 digit forms. SRGB values are gamma-encoded, so averaging them darkens the result. WCAG contrast uses relative luminance, not perceived lightness.

## Sample output

```
niqol [pass] color #1: alpha may be written as 0-1 or as a percentage
The log line reads late timestamps in a stable order, and the output file limits late timestamps for every input.
niqol [note] color #3: named CSS colors differ slightly from X11 names with the sam
niqol [repair] color #4: hex colors come in 3, 4, 6 and 8 digit forms
niqol [note] color #5: sRGB values are gamma-encoded, so averaging them darkens the
```

## Tests

Each rule has a fixture under tests/ and an expected report; the runner diffs them exactly. A fixed bug gets a new fixture.

## Choices made

Flags only, no config file. Strict by default, with flags to loosen. Ambiguity is reported, never guessed.

## History

- v0.1.0: initial tagged release.

## Scope

A dry run skips odd encodings at the end, and a baseline keeps large inputs when asked.
