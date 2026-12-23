"""Local, non-canonical French/English review of candidate DefluensCore PGFs."""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
from pathlib import Path
import sys

LANGUAGES = {"fr": "DefluensCoreFre", "en": "DefluensCoreEng"}
# Controlled ASTs from profiles/defluens-core-1/DefluensCore.gf. No text is
# interpolated into expressions. Both PGFs must preserve all the arguments.
TREES = {
    "attribute": "RealizeAttribute Mira_Subject Ready_Quality Positive_Polarity Present_Time",
    "negation": "RealizeAttribute Mira_Subject Ready_Quality Negative_Polarity Present_Time",
    "roles": "RealizeAction Lea_Subject Carry_Action Book_Object Positive_Polarity Past_Time",
}
# These probes ask about coverage. The supplied grammar has no quantity slot.
TEXTS = {
    "attachment": {"fr": "Léa regarde Mira avec des jumelles",
                   "en": "Lea watches Mira with binoculars"},
    "negated_quantity": {"fr": "Mira ne porte pas deux livres",
                         "en": "Mira does not carry two books"},
    "outside": {"fr": "Le quasar clignote", "en": "The quasar flickers"},
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def analyze(concrete, text, limit, parse_error):
    """Retain source, offsets (Unicode code points), alternatives and cutoff."""
    if not isinstance(text, str) or not text.strip() or not 1 <= limit <= 1000:
        raise ValueError("Nonempty input and an analysis limit from 1 to 1000 required")
    row = {"text": text, "span": [0, len(text)], "analyses": [], "truncated": False,
           "limit": limit, "selected_meaning": None}
    try:
        for _, tree in concrete.parse(text):
            if len(row["analyses"]) == limit:
                row["truncated"] = True
                break
            surface = concrete.linearize(tree)
            row["analyses"].append({"ast": str(tree), "realization": surface or None})
    except parse_error as exc:
        if row["analyses"]:
            raise
        row["parse_diagnostic"] = str(exc)
    analyses = row["analyses"]
    row["status"] = ("truncated" if row["truncated"] else "uncovered" if not analyses
                     else "ambiguous" if len(analyses) > 1 else "candidate")
    return row


def review(paths, limit=32, *, binding=None):
    if not 1 <= limit <= 1000:
        raise ValueError("Invalid analysis limit")
    if any(not paths[lang].is_file() for lang in LANGUAGES):
        raise FileNotFoundError("Both local DefluensCore PGFs are required")
    pgf = binding if binding is not None else importlib.import_module("pgf")
    result = {"format": "sentient.gf-local-review/1", "profile": "defluens-core-1",
              "runtime": "python-pgf" if binding is None else "test-double",
              "binding_version": getattr(pgf, "__version__", None),
              "source_language_fallback": False, "canonical": False, "activated": False,
              "languages": {}, "pairs": {}}
    for lang, name in LANGUAGES.items():
        path = paths[lang]
        fingerprint = digest(path)
        grammar = pgf.readPGF(str(path))
        if name not in grammar.languages:
            raise ValueError(f"{name} unavailable, no fallback")
        concrete = grammar.languages[name]
        cases = {}
        for key, ast in TREES.items():
            text = concrete.linearize(pgf.readExpr(ast))
            if not text or not text.strip():
                raise ValueError(f"Missing realization for {name}/{key}")
            row = analyze(concrete, text, limit, pgf.ParseError)
            row["source_ast"] = ast
            row["round_trip"] = any(a["ast"] == ast for a in row["analyses"])
            cases[key] = row
        for key, texts in TEXTS.items():
            cases[key] = analyze(concrete, texts[lang], limit, pgf.ParseError)
        if digest(path) != fingerprint:
            raise ValueError("PGF changed while reading")
        result["languages"][lang] = {"concrete": name, "effective_language": lang,
                                     "pgf_sha256": fingerprint, "cases": cases}
    for key in (*TREES, *TEXTS):
        fr, en = (result["languages"][lang]["cases"][key] for lang in LANGUAGES)
        common = sorted({a["ast"] for a in fr["analyses"]} & {a["ast"] for a in en["analyses"]})
        complete = not fr["truncated"] and not en["truncated"]
        # Shared abstract syntax is evidence for review. No sense is admitted.
        result["pairs"][key] = {"shared_asts": common, "complete_search": complete,
                                "expected_ast_observed": (TREES[key] in common if key in TREES else None)}
    rows = [row for lang in result["languages"].values() for row in lang["cases"].values()]
    result["controlled_round_trips_complete"] = (
        all(result["pairs"][key]["expected_ast_observed"] for key in TREES)
        and all(not row["truncated"] and all(a["realization"] for a in row["analyses"])
                for row in rows))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for lang in LANGUAGES:
        parser.add_argument("--" + lang, required=True, type=Path)
    parser.add_argument("--limit", type=int, default=32)
    args = parser.parse_args(argv)
    try:
        report = review({lang: getattr(args, lang) for lang in LANGUAGES}, args.limit)
    except Exception as exc:
        print(json.dumps({"status": "unavailable", "reason": str(exc),
                          "error": type(exc).__name__}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["controlled_round_trips_complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
