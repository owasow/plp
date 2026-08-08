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

import argparse, ast, csv, math, os, re, sys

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

_STRIP = [
    (re.compile(r"(?<!\\)%.*"), " "),                       # LaTeX comments
    (re.compile(r"\$\$.*?\$\$", re.S), " "),                # display math
    (re.compile(r"\$[^$]*\$"), " "),                        # inline math
    (re.compile(r"\\begin\{(equation|align|table|tabular|figure)\*?\}.*?"
                r"\\end\{\1\*?\}", re.S), " "),
    (re.compile(r"\\(pin|hardcode|Sexpr|cite[a-zA-Z]*|ref|label|includegraphics|"
                r"input|include|usepackage|documentclass|newcommand)"
                r"\s*(\[[^\]]*\])?(\{[^{}]*\})*"), " "),
    (re.compile(r"```.*?```", re.S), " "),                  # fenced code
    (re.compile(r"`[^`]*`"), " "),
    (re.compile(r"^<<[^\n]*>>=.*?^@", re.S | re.M), " "),   # Rnw chunks (ANCHORED to line-start:
    #   an unanchored <<.*?>>=.*?@ over-matches stray << / @ in prose and blanks huge spans)
]
_NOT_A_RESULT = re.compile(
    r"^(19|20)\d\d$"        # years
    r"|^[12]?\d$"           # small integers: counts, table/section numbers
    r"|^0$|^1$|^100$"
)


def estimate_undeclared(text):
    for pat, rep in _STRIP:
        text = pat.sub(rep, text)
    n = 0
    for tok in re.findall(r"(?<![\w.])-?\d[\d,]*\.?\d*(?![\w])", text):
        t = tok.replace(",", "")
        if not _NOT_A_RESULT.match(t):
            n += 1
    return n


# --- the check -------------------------------------------------------------

def load_manifest(path):
    env, meta = {}, {}
    if not os.path.exists(path):
        return env, meta
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            h = (row.get("handle") or "").strip()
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
    return out, live, estimate_undeclared(text)


def main():
    ap = argparse.ArgumentParser(description="Verify pinned numbers against the manifest.")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--manifest", default="pin_provenance.csv")
    ap.add_argument("--strict", action="store_true",
                    help="also exit nonzero on unresolved handles")
    a = ap.parse_args()

    env, meta = load_manifest(a.manifest)
    if not env and not meta:
        print(f"note: no manifest at {a.manifest} -- every handle will read as unresolved\n",
              file=sys.stderr)

    recs, live, undecl = [], 0, 0
    for f in a.files:
        if not os.path.exists(f):
            sys.exit(f"cannot read {f}")
        r, l, u = check_file(f, env, meta)
        recs += r; live += l; undecl += u

    bad = [r for r in recs if r["kind"] == "MISMATCH"]
    unres = [r for r in recs if r["kind"] in ("unresolved", "unparseable")]
    n = {k: sum(1 for r in recs if r["kind"] == k) for k in
         ("pinned_ok", "derived_ok", "predicate_ok", "hardcode")}
    total = len(recs) + live + undecl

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
          f"    [{len(recs) + live} exact, {undecl} estimated]")
    print(f"  {live:4d}  live (\\Sexpr)")
    print(f"  {n['pinned_ok']:4d}  pinned to a manifest handle")
    print(f"  {n['derived_ok']:4d}  derived, verified")
    print(f"  {n['predicate_ok']:4d}  predicate, holds")
    print(f"  {len(bad):4d}  MISMATCHED" + ("   <-- see below" if bad else ""))
    print(f"  {len(unres):4d}  unresolved / unparseable")
    print(f"  {n['hardcode']:4d}  declared hardcodes")
    print(f"  {undecl:4d}  undeclared literals   (ESTIMATED -- heuristic scan)")

    # The composition must reconcile with the total, or the report is exactly the kind
    # of unaudited summary statistic this kit exists to complain about.
    shown = live + sum(n.values()) + len(bad) + len(unres) + undecl
    assert shown == total, f"composition {shown} != total {total} -- report bug"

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

    if bad or conflicts:
        sys.exit(1)
    if a.strict and unres:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
