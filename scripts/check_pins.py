#!/usr/bin/env python3
"""pin check --- verify every pinned number against the manifest. Deterministically.

    python3 check_pins.py paper.Rnw [more files...] [--manifest pin_provenance.csv]

WHY THIS IS A SEPARATE KIND OF TOOL FROM AN AI AUDITOR
------------------------------------------------------
An AI reviewer returns *evidence*: findings with unknown recall, needing adjudication.
This returns a *proof over a declared set*: every rung-2 and rung-3 pin either matches
its manifest entry or does not, decided by arithmetic, with recall 1.0 over the pinned
set by construction. Run it twice, get the same answer. No model, no network, no vendor,
no per-run cost, and it still runs in twenty years.

That is what lets it FAIL A BUILD. You cannot halt CI on a probabilistic finding -- the
false positives get it switched off. You can halt on a string comparison.

The two are complements, not substitutes: a probabilistic tool is good at raising
*coverage* (spotting undeclared numbers, proposing bindings); this enforces what was
declared. AI proposes; the manifest disposes.

HONEST SCOPE -- read this before quoting the output
---------------------------------------------------
The guarantee is COMPLETE OVER THE DECLARED SET and says nothing about undeclared
numbers. So the composition report separates two kinds of count, and the tool refuses to
blur them:

  EXACT      pins found, resolved, evaluated, matched/mismatched. Enumerated.
  ESTIMATED  undeclared bare literals. A heuristic scan of prose; over- and
             under-counts are both possible. Never report it as exact.

A denominator you estimated does not make the numerator less exact -- but reporting
"96% pinned" without saying which half was estimated is precisely the unbound literal
this project exists to complain about. The report labels it. Keep the label.

COMPARISON RULE (deterministic, and stated because it must be)
--------------------------------------------------------------
A literal declares its own display precision. `0.07` claims two decimals; `13` claims
zero. A computed or manifest value MATCHES iff it lies within half a unit of the last
printed place -- i.e. |computed - literal| <= 0.5 * 10^-d, where d is the number of
decimals in the literal. That is exactly the set of values that could legitimately round
to what was printed, under either rounding convention, so the check is agnostic to
round-half-up vs round-half-even. Commas, %, $, and surrounding whitespace are stripped
before parsing.

EXIT CODES (so this can gate a build)
-------------------------------------
  0  no mismatches
  1  at least one MISMATCH -- a pinned literal disagrees with its manifest/derivation,
     or a pinned predicate evaluated False. This is the "interrupt" case.
  2  usage / unreadable input

Unresolved handles are NOT an error (ladder rung 4): they are recorded and reported.
Pass --strict to fail on them too.
"""

import argparse, ast, csv, datetime, math, os, re, sys

# --- safe evaluation -------------------------------------------------------
# Rung-3 handles are EVALUATED, so the grammar is a whitelist, not a sandbox around
# eval(). Nothing outside these node types is accepted; an unknown node is a parse
# failure, not a silent skip.

_FUNCS = {"log": math.log, "exp": math.exp, "abs": abs, "sqrt": math.sqrt,
          "round": round, "min": min, "max": max}
_BINOP = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b,
          ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b,
          ast.Pow: lambda a, b: a ** b, ast.Mod: lambda a, b: a % b}
_CMP = {ast.Lt: lambda a, b: a < b, ast.Gt: lambda a, b: a > b,
        ast.LtE: lambda a, b: a <= b, ast.GtE: lambda a, b: a >= b,
        ast.Eq: lambda a, b: a == b, ast.NotEq: lambda a, b: a != b}


class Unresolved(Exception):
    """A bare name with no manifest entry -- degrade to rung 4, never an error."""


def _ev(node, env):
    if isinstance(node, ast.Expression):
        return _ev(node.body, env)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError(f"non-numeric constant {node.value!r}")
    if isinstance(node, ast.Name):
        if node.id not in env:
            raise Unresolved(node.id)
        return env[node.id]
    if isinstance(node, ast.UnaryOp):
        v = _ev(node.operand, env)
        if isinstance(node.op, ast.USub):
            return -v
        if isinstance(node.op, ast.UAdd):
            return v
        if isinstance(node.op, ast.Not):
            return not v
        raise ValueError("unsupported unary operator")
    if isinstance(node, ast.BinOp):
        op = _BINOP.get(type(node.op))
        if op is None:
            raise ValueError("unsupported binary operator")
        return op(_ev(node.left, env), _ev(node.right, env))
    if isinstance(node, ast.Compare):
        # chained comparisons (0 < p < 0.05) evaluate left-to-right, as in Python
        left, ok = _ev(node.left, env), True
        for o, c in zip(node.ops, node.comparators):
            fn = _CMP.get(type(o))
            if fn is None:
                raise ValueError("unsupported comparison")
            right = _ev(c, env)
            ok = ok and fn(left, right)
            left = right
        return ok
    if isinstance(node, ast.BoolOp):
        vals = [_ev(v, env) for v in node.values]
        return all(vals) if isinstance(node.op, ast.And) else any(vals)
    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in _FUNCS:
            raise ValueError("only log/exp/abs/sqrt/round/min/max may be called")
        if node.keywords:
            raise ValueError("keyword arguments are not permitted")
        return _FUNCS[node.func.id](*[_ev(a, env) for a in node.args])
    raise ValueError(f"unsupported syntax: {type(node).__name__}")


def safe_eval(expr, env):
    # Collapse ALL internal whitespace before parsing. A derivation slot is often wrapped
    # across lines for readability, and Python's implicit line-joining only applies inside
    # brackets -- so `= hi_riot\n  - lo_riot` raised "unexpected indent" while the identical
    # bracketed form evaluated fine. Since the grammar admits no string literals (a
    # non-numeric constant is rejected in _ev), whitespace is never semantic here and
    # flattening is safe. Failing to flatten made the pin fail OPEN: it landed in
    # `unparseable`, which does not fail a build without --strict.
    return _ev(ast.parse(" ".join(expr.split()), mode="eval"), env)


# --- source parsing --------------------------------------------------------
# Brace matching, not regex: a claim slot may legitimately contain \emph{...},
# math, or nested groups, and a regex for {(.*?)}{(.*?)} silently truncates them.

def _match_brace(s, i):
    """s[i] == '{'; return index just past the matching '}', or -1."""
    depth = 0
    while i < len(s):
        if s[i] == "\\":
            i += 2
            continue
        if s[i] == "{":
            depth += 1
        elif s[i] == "}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return -1


def find_macros(text, name):
    """Yield (value, handle, char_offset) for each \\name{..}{..}."""
    for m in re.finditer(r"\\" + name + r"\s*\{", text):
        a = text.index("{", m.start())
        b = _match_brace(text, a)
        if b < 0:
            continue
        rest = text[b:]
        m2 = re.match(r"\s*\{", rest)
        if not m2:
            continue
        c = b + m2.end() - 1
        d = _match_brace(text, c)
        if d < 0:
            continue
        yield text[a + 1:b - 1], text[c + 1:d - 1], m.start()


NUMERIC = re.compile(r"^-?\d*\.?\d+$")


def parse_literal(s):
    """Strip presentation and return a float, or None if the slot is not a number."""
    t = re.sub(r"\\[a-zA-Z]+|[\s,${}%]|\\,|~", "", s).strip()   # strip LaTeX braces too: 1{,}346 -> 1346
    t = t.replace("\u2212", "-").replace("\u2013", "-")
    return float(t) if NUMERIC.match(t) else None


def decimals(s):
    t = re.sub(r"[^0-9.]", "", s)
    return len(t.split(".", 1)[1]) if "." in t else 0


def matches(computed, literal_str):
    """Within half a unit of the last printed place. See COMPARISON RULE above."""
    lit = parse_literal(literal_str)
    if lit is None:
        return None
    return abs(computed - lit) <= 0.5 * 10 ** (-decimals(literal_str)) + 1e-12


def line_of(text, off):
    return text.count("\n", 0, off) + 1


# --- undeclared-literal heuristic -----------------------------------------
# ESTIMATED, not exact. Blank out macros, math, comments and the usual
# non-reported numerals, then count what still looks like a reported number.
#
# Two rules learned from an outside user's paper (2026-12):
#   * A dollar sign is not always math. `\$10 million` is an escaped currency sign, and in
#     Markdown `$10 million` is currency by pandoc's rule (a closing $ must touch the text
#     before it and must not be followed by a digit). Reading either as the start of inline
#     math blanked everything up to the next dollar sign, across paragraphs.
#   * A result written in words ("about two percentage points") is still a reported number.
#     It is counted on its own line, since the word scan is looser than the digit scan.

_BODY = r"(?:\\.|[^$\\\n]|\n(?![ \t]*\n))*?"          # math body: escapes allowed, never across a blank line
_MATH_DISPLAY = re.compile(r"(?<!\\)\$\$.*?(?<!\\)\$\$", re.S)
_MATH_TEX = re.compile(r"(?<!\\)\$" + _BODY + r"\$", re.S)
_MATH_MD = re.compile(r"(?<!\\)\$(?=\S)" + _BODY + r"(?<=\S)\$(?!\d)", re.S)
_MATH_PAREN = re.compile(r"(?<!\\)\\\(.*?\\\)|(?<!\\)\\\[.*?\\\]", re.S)
_ENVS = re.compile(r"\\begin\{(equation|align|table|tabular|figure)\*?\}.*?"
                   r"\\end\{\1\*?\}", re.S)
_MACROS = re.compile(r"\\(pin|hardcode|Sexpr|cite[a-zA-Z]*|ref|label|includegraphics|"
                     r"input|include|usepackage|documentclass|newcommand)"
                     r"\s*(\[[^\]]*\])?(\{[^{}]*\})*")
_FENCED = re.compile(r"```.*?```", re.S)
_BACKTICK = re.compile(r"`[^`]*`")
_RNW_CHUNK = re.compile(r"^<<[^\n]*>>=.*?^@", re.S | re.M)   # ANCHORED to line-start: an
#   unanchored <<.*?>>=.*?@ over-matches stray << / @ in prose and blanks huge spans


def _strip_list(latex):
    """What to blank before counting. `%` starts a comment only in LaTeX sources; in
    Markdown it is a percent sign, and comments are <!-- -->."""
    comment = _LATEX_COMMENT if latex else _HTML_COMMENT
    inline = _MATH_TEX if latex else _MATH_MD
    return [_FENCED, _RNW_CHUNK, comment, _MATH_DISPLAY, inline, _MATH_PAREN,
            _ENVS, _MACROS, _BACKTICK, _ISO_DATE]


_NOT_A_RESULT = re.compile(
    r"^(1[5-9]|20)\d\d$"    # years
    r"|^[12]?\d$"           # small integers: counts, table/section numbers
    r"|^0$|^1$|^100$"
)
_YEAR = re.compile(r"^(1[5-9]|20)\d\d$")
_ISO_DATE = re.compile(r"(?<!\d)\d{4}-\d{2}-\d{2}(?!\d)")
# A small integer IS a result when a unit is attached: "3 percent", "\$10 million".
_UNIT = (r"(?:\\?%|per\s?cent(?:age)?\b|pp\b|million\b|billion\b|trillion\b|thousand\b|"
         r"times\b|-?fold\b|standard\s+deviations?\b)")
_UNIT_AFTER = re.compile(r"\s*(?:\\,|~)?\s*" + _UNIT, re.I)
_NUMBER = re.compile(r"(?<![\w.])-?\d[\d,]*\.?\d*(?![\w])")

_W = (r"(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|"
      r"fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|"
      r"eighty|ninety|hundred|half)")
_FRAC = r"(?:half|halves|thirds?|quarters?|fifths?|sixths?|tenths?)"
_WORD_NUMBER = re.compile(
    r"\b" + _W + r"(?:[- ]" + _W + r")?(?:\s+and\s+a\s+half)?[\s-]+"
    r"(?:per\s?cent(?:age\s+points?)?|million|billion|trillion|thousand|times|fold|"
    r"standard\s+deviations?)\b"                                  # "two percentage points"
    r"|\b(?:a|one|two|three|four)[- ]" + _FRAC + r"\b"            # "one-third", "a quarter"
    r"|\b" + _W + r"\s+in\s+(?:" + _W + r"|\d+)\b"                # "one in five"
    r"|\btwice\s+as\b",
    re.I)


def _blank(m):
    return re.sub(r"[^\n]", " ", m.group(0))      # keep offsets and line numbers


def find_undeclared(text, latex=True):
    """Return (digits, words): two lists of (offset, token) for numbers in prose that no
    pin, hardcode or live expression accounts for. ESTIMATED."""
    for pat in _strip_list(latex):
        text = pat.sub(_blank, text)
    digits = []
    for m in _NUMBER.finditer(text):
        t = m.group(0).replace(",", "")
        if _NOT_A_RESULT.match(t):
            if _YEAR.match(t):
                continue
            currency = text[max(0, m.start() - 1):m.start()] == "$"
            if not (currency or _UNIT_AFTER.match(text, m.end())):
                continue
        digits.append((m.start(), m.group(0)))
    words = [(m.start(), " ".join(m.group(0).split())) for m in _WORD_NUMBER.finditer(text)]
    return digits, words


def estimate_undeclared(text, latex=True):
    digits, words = find_undeclared(text, latex)
    return len(digits), len(words)


# --- the check -------------------------------------------------------------

def load_manifest(path):
    env, meta = {}, {}
    if not os.path.exists(path):
        return env, meta
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            h = (row.get("handle") or row.get("key") or "").strip()   # spec says handle; some projects say key
            if not h:
                continue
            meta[h] = row
            try:
                env[h] = float((row.get("value") or "").strip())
            except ValueError:
                pass                       # non-numeric manifest entries: recorded, not evaluable
    return env, meta


def check_file(path, env, meta):
    text = open(path, encoding="utf-8", errors="replace").read()
    out = []
    for value, handle, off in list(find_macros(text, "pin")) + \
                              [(v, "~" + h, o) for v, h, o in find_macros(text, "hardcode")]:
        h, ln = handle.strip(), line_of(text, off)
        rec = {"file": path, "line": ln, "value": value, "handle": h}

        if h.startswith("~"):
            rec["kind"] = "hardcode"
        elif h.startswith("="):
            expr = h[1:].strip()
            try:
                got = safe_eval(expr, env)
            except Unresolved as u:
                rec.update(kind="unresolved", detail=f"handle '{u.args[0]}' not in manifest")
            except Exception as e:                       # malformed expression: report, don't crash
                rec.update(kind="unparseable", detail=str(e))
            else:
                if isinstance(got, bool):
                    # predicate pin: the first slot is a CLAIM, not a number.
                    rec.update(kind="predicate_ok" if got else "MISMATCH",
                               detail=f"predicate `{expr}` evaluated {got}")
                else:
                    ok = matches(got, value)
                    if ok is None:
                        rec.update(kind="unparseable",
                                   detail=f"`{expr}` = {got:g} but slot 1 is not numeric")
                    else:
                        rec.update(kind="derived_ok" if ok else "MISMATCH",
                                   detail=f"`{expr}` = {got:.6g}, prose says {value}")
        elif h in env:
            ok = matches(env[h], value)
            rec.update(kind="pinned_ok" if ok else "MISMATCH",
                       detail=f"manifest {h} = {env[h]:g}, prose says {value}")
            if ok is None:
                rec.update(kind="unparseable", detail="slot 1 is not numeric")
        elif h in meta:
            rec.update(kind="unresolved", detail=f"handle '{h}' has a non-numeric value")
        else:
            rec.update(kind="unresolved", detail=f"handle '{h}' not in manifest")
        out.append(rec)

    live = len(re.findall(r"\\Sexpr\s*\{", text))
    digits, words = find_undeclared(text, path.lower().endswith(_LATEX_EXT))
    where = [(path, line_of(text, o), tok, kind)
             for kind, found in (("number", digits), ("words", words)) for o, tok in found]
    return out, live, len(digits), len(words), sorted(where)


# --- orphan report ---------------------------------------------------------
# pin_record() upserts by handle and never deletes, so the manifest only grows. A pin a
# script stops producing keeps its last value and still resolves -- and on the Overleaf
# path the manifest is the only source, so a stale row resolves with no warning. The
# manifest is a cache, and this is the check on its rows. It is a REPORT: it never
# changes the exit code. --prune removes rows that look retired AND that nothing cites.
#
# "Cited nowhere" alone is not "retired": a project may record a row for every table
# cell, and prose cites few of them. A retired row is one its producer has stopped
# making -- the producer re-ran without re-recording it, or the producer is gone.
#
# "Cited" means cited in LIVE text: a citation that survives only in a comment does not
# keep a row alive, because a comment is exactly where retired prose goes.

_LATEX_EXT = (".tex", ".rnw", ".ltx")
_CHUNK = re.compile(r"^<<[^\n]*>>=[^\n]*\n.*?^@[^\n]*$"            # Rnw chunk
                    r"|^```+\s*\{[^\n]*\n.*?^```+[^\n]*$",          # Rmd / qmd code chunk
                    re.S | re.M)
_HASH_LINE = re.compile(r"^[ \t]*#.*$", re.M)
_LATEX_COMMENT = re.compile(r"(?<!\\)%.*")
_HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)
_PIN_CALL = re.compile(r"\bpin\(\s*[\"']([^\"']+)[\"']")              # \Sexpr{pin("k")}, `r pin("k")`


def live_text(text, path):
    """Drop comments: whole-line # comments inside code chunks; % comments (LaTeX
    sources) or <!-- --> comments (Markdown sources) in prose."""
    out, last = [], 0
    for m in _CHUNK.finditer(text):
        out.append(("prose", text[last:m.start()]))
        out.append(("code", m.group(0)))
        last = m.end()
    out.append(("prose", text[last:]))
    latex = path.lower().endswith(_LATEX_EXT)
    parts = []
    for kind, t in out:
        if kind == "code":
            parts.append(_HASH_LINE.sub("", t))
        elif latex:
            parts.append(_LATEX_COMMENT.sub("", t))
        else:
            parts.append(_HTML_COMMENT.sub("", t))
    return "".join(parts)


def _expr_names(expr):
    try:
        tree = ast.parse(" ".join(expr.split()), mode="eval")
    except SyntaxError:
        return set(re.findall(r"[A-Za-z_][A-Za-z0-9_.]*", expr))
    return {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}


def cited_keys(text, path):
    """Manifest keys a document cites in live text: \\pin second slots (keys, and the
    names inside = derivations) and pin("key") calls."""
    t = live_text(text, path)
    keys = set(_PIN_CALL.findall(t))
    for _, handle, _ in find_macros(t, "pin"):
        h = handle.strip()
        keys |= _expr_names(h[1:]) if h.startswith("=") else {h}
    return keys


def _search_dirs(manifest):
    """Where a row's `script` path may be relative to: the working directory, the
    manifest's folder, and each folder above it up to the repository root."""
    dirs, d = [os.getcwd()], os.path.dirname(os.path.abspath(manifest))
    while True:
        dirs.append(d)
        parent = os.path.dirname(d)
        if os.path.isdir(os.path.join(d, ".git")) or parent == d:
            return dirs
        d = parent


def producer_missing(script, dirs):
    s = (script or "").strip()
    if not s or s == "NA":
        return False                       # no producer recorded: nothing to look for
    if os.path.isabs(s):
        return not os.path.exists(s)
    return not any(os.path.exists(os.path.join(d, s)) for d in dirs)


def prune_manifest(path, drop):
    """Remove rows whose key is in `drop`, keeping every other row byte-for-byte (so the
    git diff shows only the deletions, whatever quoting the writer used)."""
    text = open(path, newline="").read()
    buf = []

    def lines():
        for ln in text.splitlines(keepends=True):
            buf.append(ln)
            yield ln

    reader = csv.reader(lines())
    header = next(reader)
    col = header.index("handle") if "handle" in header else header.index("key")
    kept, gone = ["".join(buf)], 0
    buf.clear()
    for rec in reader:
        raw = "".join(buf)
        buf.clear()
        if rec and rec[col].strip() in drop:
            gone += 1
        else:
            kept.append(raw)
    with open(path, "w", newline="") as fh:
        fh.write("".join(kept))
    return gone


def _stamp(row):
    try:
        return datetime.datetime.strptime((row.get("generated") or "").strip(), "%Y-%m-%dT%H:%M:%S%z")
    except ValueError:
        return None


def superseded(meta, gap=datetime.timedelta(hours=1)):
    """Rows their producer has re-run past without re-recording. Each run of a chunk (or
    script) re-stamps every pin it makes, so a row more than `gap` older than the newest
    row from the same producer was not made on that producer's latest run. The producer
    is script + chunk when the manifest has a chunk column, else script alone (coarser:
    a cached chunk that did not re-run can then look superseded). Heuristic, so the
    report says "probably"."""
    newest, prod = {}, {}
    for h, row in meta.items():
        script = (row.get("script") or "").strip()
        t = _stamp(row)
        if not script or script == "NA" or t is None:
            continue
        prod[h] = (script, (row.get("chunk") or "").strip())
        newest[prod[h]] = max(newest.get(prod[h], t), t)
    return {h for h, p in prod.items() if newest[p] - _stamp(meta[h]) > gap}


def orphan_report(meta, cited, manifest, show, prune):
    dirs = _search_dirs(manifest)
    uncited = {h for h in meta if h not in cited}
    gone = {h for h, row in meta.items() if producer_missing(row.get("script"), dirs)}
    stale = superseded(meta)
    retired = (gone | stale) & uncited                  # what --prune removes
    live_stale = (gone | stale) & cited                 # the dangerous case: prose cites a dead row
    print(f"\nmanifest: {len(meta)} row{'' if len(meta) == 1 else 's'};  {len(stale)} probably superseded"
          f" (producer re-ran without re-recording);  {len(gone)} whose producer was not found;"
          f"  {len(uncited)} cited nowhere live")
    if live_stale:
        print(f"  {len(live_stale)} of the superseded or producer-not-found rows are STILL CITED  <-- see below")
    if not show and not prune and (retired or len(uncited) > len(retired)):
        print("  (--orphans lists them; --prune removes superseded or producer-not-found rows nothing cites)")

    def row_line(h):
        r = meta[h]
        where = (r.get("script") or "").strip() + (":" + r["chunk"].strip() if (r.get("chunk") or "").strip() else "")
        return f"  {h}  [{where}  {(r.get('generated') or '').strip()}]"

    if live_stale:
        print(f"\nSTILL CITED but superseded or producer not found ({len(live_stale)}) -- the prose may be citing a dead value:")
        for h in sorted(live_stale):
            print(row_line(h))
    if show or prune:
        if retired:
            print(f"\nretired: superseded or producer not found, cited nowhere live ({len(retired)}):")
            for h in sorted(retired):
                print(row_line(h) + ("   producer not found" if h in gone else ""))
        rest = sorted(uncited - retired)
        if rest:
            print(f"\ncited nowhere live, still produced ({len(rest)}) -- often normal (a table cell's"
                  f" provenance row); kept by --prune:")
            for h in rest:
                print(row_line(h))
    if prune and retired:
        n = prune_manifest(manifest, retired)
        print(f"\npruned {n} retired rows from {manifest}  (review with git diff)")


def main():
    ap = argparse.ArgumentParser(description="Verify pinned numbers against the manifest.")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--manifest", default="pin_provenance.csv")
    ap.add_argument("--strict", action="store_true",
                    help="also exit nonzero on unresolved handles")
    ap.add_argument("--orphans", action="store_true",
                    help="list manifest rows that look retired (producer re-ran without them, or is "
                         "gone) and rows cited nowhere live")
    ap.add_argument("--prune", action="store_true",
                    help="delete retired rows that nothing cites (implies --orphans); pass EVERY file "
                         "that cites the manifest, or rows still in use can go")
    ap.add_argument("--also-cites", nargs="+", default=[], metavar="FILE",
                    help="more files that use manifest keys (e.g. a script that reads the manifest "
                         "directly); a quoted key in their live text counts as a citation")
    ap.add_argument("--show-undeclared", action="store_true",
                    help="list where each estimated undeclared number was found (file:line)")
    a = ap.parse_args()

    env, meta = load_manifest(a.manifest)
    if not env and not meta:
        print(f"note: no manifest at {a.manifest} -- every handle will read as unresolved\n",
              file=sys.stderr)

    recs, live, undecl, undecl_w, where, cited = [], 0, 0, 0, [], set()
    for f in a.files:
        if not os.path.exists(f):
            sys.exit(f"cannot read {f}")
        r, l, u, uw, wh = check_file(f, env, meta)
        recs += r; live += l; undecl += u; undecl_w += uw; where += wh
        cited |= cited_keys(open(f, encoding="utf-8", errors="replace").read(), f)
    for f in a.also_cites:
        if not os.path.exists(f):
            sys.exit(f"cannot read {f}")
        t = live_text(open(f, encoding="utf-8", errors="replace").read(), f)
        cited |= {h for h in meta if re.search(r"[\"']" + re.escape(h) + r"[\"']", t)}
        cited |= cited_keys(t, f)

    bad = [r for r in recs if r["kind"] == "MISMATCH"]
    unres = [r for r in recs if r["kind"] in ("unresolved", "unparseable")]
    n = {k: sum(1 for r in recs if r["kind"] == k) for k in
         ("pinned_ok", "derived_ok", "predicate_ok", "hardcode")}
    total = len(recs) + live + undecl + undecl_w

    # value-based conflicting-literal: one handle pinned with two genuinely different values.
    # Cosmetic formatting (1,346 vs 1{,}346) normalizes away via parse_literal, so only a real
    # disagreement flags -- a checker for numbers must compare numbers, not strings.
    #
    # UNRESOLVED AND UNPARSEABLE PINS PARTICIPATE. Rung 4 -- a handle pinned before it exists
    # in the manifest -- is an explicitly valid ladder state, and it is the *drafting* state,
    # so it is the common case rather than an edge case. Two different literals under one
    # handle contradict each other whether or not the handle resolves; excluding them made the
    # check blind to exactly the failure it exists for (one rounding decision propagated by
    # hand to N places, then re-rounded in only some of them).
    #
    # Hardcodes stay out on purpose: their second slot is a human *reason*, not an identity
    # key, and two constants may legitimately share one justification.
    by_handle = {}
    for r in recs:
        if r["kind"] in ("pinned_ok", "derived_ok", "MISMATCH", "unresolved", "unparseable"):
            lit = parse_literal(r["value"])
            by_handle.setdefault(r["handle"], set()).add(lit if lit is not None else r["value"])
    conflicts = {h: v for h, v in by_handle.items() if len(v) > 1}

    print(f"{total} reported numbers"
          f"    [{len(recs) + live} exact, {undecl + undecl_w} estimated]")
    print(f"  {live:4d}  live (\\Sexpr)")
    print(f"  {n['pinned_ok']:4d}  pinned to a manifest handle")
    print(f"  {n['derived_ok']:4d}  derived, verified")
    print(f"  {n['predicate_ok']:4d}  predicate, holds")
    print(f"  {len(bad):4d}  MISMATCHED" + ("   <-- see below" if bad else ""))
    print(f"  {len(unres):4d}  unresolved / unparseable")
    print(f"  {n['hardcode']:4d}  declared hardcodes")
    print(f"  {undecl:4d}  undeclared literals   (ESTIMATED -- heuristic scan)")
    print(f"  {undecl_w:4d}  undeclared, in words  (ESTIMATED -- e.g. 'two percentage points')")

    # The composition must reconcile with the total, or the report is exactly the kind
    # of unaudited summary statistic this kit exists to complain about.
    shown = live + sum(n.values()) + len(bad) + len(unres) + undecl + undecl_w
    assert shown == total, f"composition {shown} != total {total} -- report bug"

    if a.show_undeclared and where:
        print("\nundeclared (ESTIMATED):")
        for f, ln, tok, kind in where:
            print(f"  {f}:{ln}  {tok}" + ("   [words]" if kind == "words" else ""))
    if unres:
        print("\nunresolved:")
        for r in unres:
            print(f"  {r['file']}:{r['line']}  \\pin{{{r['value']}}}{{{r['handle']}}}"
                  f"  -- {r['detail']}")
    if bad:
        print(f"\nMISMATCH ({len(bad)}):")
        for r in bad:
            print(f"  {r['file']}:{r['line']}  \\pin{{{r['value']}}}{{{r['handle']}}}"
                  f"\n      {r['detail']}")
    if conflicts:
        print(f"\nCONFLICTING-LITERAL ({len(conflicts)}):  one handle, two different values")
        for h, vals in conflicts.items():
            print(f"  {h}: {sorted(str(v) for v in vals)}")

    if meta:
        orphan_report(meta, cited, a.manifest, a.orphans, a.prune)

    if bad or conflicts:
        sys.exit(1)
    if a.strict and unres:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
