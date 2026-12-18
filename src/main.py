"""niqol: oklch lint.

Reads one color value per line (hex, rgb(), hsl(), oklch() or a CSS name),
converts it to OKLCH and reports what is risky or can be rewritten.

>>> to_oklch(1, 0, 0)
(0.628, 0.2577, 29.23)
>>> parse("#f00")[0]
(1.0, 0.0, 0.0, 1.0)
>>> check("#ff0000")[:2]
('repair', 'hex form #ff0000 can be written as oklch(0.628 0.2577 29.23)')
>>> check("hsl(0 100% 50%)")[0]
'repair'
>>> check("green")[0]
'note'
>>> check("oklch(0.7 0.4 150)")[1]
'out of the sRGB gamut, will be clipped'
>>> check("oklch(70% 0.1 150 / 50%)")[0]
'note'
>>> check("nope")[0]
'note'
>>> run([])
2
"""
import colorsys
import json
import math
import re
import sys

VERSION = "0.3.6"

NAMED = {"red": "#ff0000", "green": "#008000", "blue": "#0000ff", "white": "#ffffff", "black": "#000000",
         "gray": "#808080", "maroon": "#800000", "purple": "#800080", "orange": "#ffa500",
         "rebeccapurple": "#663399", "teal": "#008080", "navy": "#000080"}
X11_DIFFERS = {"green": "#00ff00", "gray": "#bebebe", "maroon": "#b03060", "purple": "#a020f0"}


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def delin(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * abs(c) ** (1 / 2.4) - 0.055


def to_oklch(r, g, b):
    """Convert sRGB (0-1) to OKLCH, rounded for display."""
    r, g, b = lin(r), lin(g), lin(b)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    bb = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    c = math.hypot(a, bb)
    h = math.degrees(math.atan2(bb, a)) % 360 if c > 1e-4 else 0
    return round(L, 3), round(c, 4), round(h, 2)


def in_gamut(L, c, h):
    a, b = c * math.cos(math.radians(h)), c * math.sin(math.radians(h))
    l, m, s = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    rgb = (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
           -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)
    return all(-0.0005 <= x <= 1.0005 for x in rgb)


def parse(v):
    """Return ((r, g, b, alpha), kind, alpha_was_percent) for sRGB-based forms, or None."""
    v = v.strip().lower()
    if v in NAMED:
        return parse(NAMED[v])[0], "name", False
    m = re.fullmatch(r"#([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})", v)
    if m:
        h = m.group(1)
        h = "".join(c * 2 for c in h) if len(h) in (3, 4) else h
        n = [int(h[i:i + 2], 16) / 255 for i in range(0, len(h), 2)]
        return (n[0], n[1], n[2], n[3] if len(n) > 3 else 1.0), "hex", False
    m = re.fullmatch(r"(rgb|hsl)a?\(\s*([^)]*)\)", v)
    if m:
        nums = re.split(r"[\s,/]+", m.group(2).strip())
        pct_alpha = len(nums) > 3 and nums[3].endswith("%")
        try:
            vals = [float(x.rstrip("%deg")) if x.rstrip("%deg") else 0 for x in nums]
        except ValueError:
            return None
        alpha = (vals[3] / 100 if pct_alpha else vals[3]) if len(vals) > 3 else 1.0
        if m.group(1) == "rgb" and len(vals) >= 3:
            return (vals[0] / 255, vals[1] / 255, vals[2] / 255, alpha), "rgb", pct_alpha
        if len(vals) >= 3:
            r, g, b = colorsys.hls_to_rgb(vals[0] / 360 % 1, vals[2] / 100, vals[1] / 100)
            return (r, g, b, alpha), "hsl", pct_alpha
    return None


def check(line):
    """Return (status, note, rewritten_value) for one color."""
    v = line.strip()
    m = re.fullmatch(r"oklch\(\s*([\d.]+)(%?)\s+([\d.]+)\s+([\d.]+)(?:deg)?\s*(?:/\s*([\d.]+%?))?\s*\)", v.lower())
    if m:
        L = float(m.group(1)) / (100 if m.group(2) else 1)
        c, h = float(m.group(3)), float(m.group(4))
        if not 0 <= L <= 1 or not 0 <= h <= 360:
            return "note", "lightness must be 0-1 (or a percentage) and hue 0-360", v
        if m.group(5) and m.group(5).endswith("%"):
            return "note", "alpha written as a percentage; 0-1 is the more portable form", v
        if c > 0.37 or not in_gamut(L, c, h):
            return "note", "out of the sRGB gamut, will be clipped", v
        return "pass", "oklch in gamut", v
    p = parse(v)
    if not p:
        return "note", "not a recognised color value", v
    (r, g, b, a), kind, pct = p
    L, c, h = to_oklch(r, g, b)
    out = "oklch(%s %s %s%s)" % (L, c, h, " / %s" % round(a, 3) if a < 1 else "")
    if kind == "name":
        low = v.lower()
        if low in X11_DIFFERS:
            return "note", "named CSS color %s is %s, X11 spells the same name %s" % (low, NAMED[low], X11_DIFFERS[low]), v
        return "pass", "named CSS color %s is %s" % (low, NAMED[low]), v
    if kind == "hsl":
        return "repair", "HSL lightness is not perceptually uniform; OKLCH is closer: %s" % out, out
    if pct:
        return "note", "alpha written as a percentage; 0-1 is the more portable form", out
    return "repair", "%s form %s can be written as %s" % (kind, v, out), out


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    stdin = write = nd = False
    files, i = [], 0
    while i < len(argv):
        a = argv[i]
        if a == "-":
            stdin = True
        elif a == "--write":
            write = True
        elif a == "--format":
            i += 1
            if i >= len(argv) or argv[i] != "ndjson":
                print("niqol: --format only supports ndjson", file=sys.stderr)
                return 2
            nd = True
        elif a.startswith("--"):
            print("niqol: unknown option " + a, file=sys.stderr)
            return 2
        else:
            files.append(a)
        i += 1
    if not files and not stdin:
        print("usage: niqol FILE", file=sys.stderr)
        return 2
    try:
        fh = sys.stdin if stdin else open(files[0], encoding="utf-8")
    except OSError:
        print("niqol: cannot read " + files[0], file=sys.stderr)
        return 2
    code, n, out = 0, 0, []
    try:
        for line in fh:
            if not line.strip() or line.startswith(("# ", "//")):
                continue
            n += 1
            status, note, fixed = check(line)
            out.append(fixed)
            code = 1 if status != "pass" else code
            print(json.dumps({"color": n, "status": status, "note": note}) if nd
                  else "niqol [%s] color #%d: %s" % (status, n, note))
    except UnicodeDecodeError:
        print("niqol: cannot read " + ("stdin" if stdin else files[0]), file=sys.stderr)
        return 2
    if write:
        data = "".join(o + "\n" for o in out)
        if stdin:
            sys.stdout.write(data)
        else:
            with open(files[0] + ".fixed", "w", encoding="utf-8") as f:
                f.write(data)
    return code


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
