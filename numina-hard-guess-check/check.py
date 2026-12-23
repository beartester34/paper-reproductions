"""Recompute the Numina-HARD-guess gap with and without placeholder answers.

Usage: python3 check.py PATH_TO_AUTHORS_REPO
Standard library only. No model calls. Exits 1 if any number differs.
"""
import json
import sys
from pathlib import Path

JUDGES = ["gpt-5.4", "gemini-3.1-pro", "qwen3-235b"]
MODELS = ["claude-haiku-4.5", "claude-sonnet-4.5", "command-a", "llama-3.1-8b",
          "llama-3.3-70b", "mistral-small-3.2-24b", "nova-pro-v1", "qwen2.5-72b"]
PLACEHOLDERS = {"proof", "notfound", "not found", ""}
THRESHOLD = 6.5


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def score_rows(data, stage):
    """(pid, model) -> (answer correct, solution correct), for scored pairs only."""
    verif = load(data / stage / "answer_verification.json")
    grades = [load(data / stage / f"grading_{j}.json") for j in JUDGES]
    rows = {}
    for key, v in verif.items():
        pid, model = key.split("__", 1)
        scores = [g[key]["score"] for g in grades
                  if g.get(key) and g[key].get("score") is not None]
        if v.get("answer_correct") is None or len(scores) < 2:
            continue
        ok = bool(v["answer_correct"])
        rows[pid, model] = (ok, ok and sum(scores) / len(scores) > THRESHOLD)
    return rows


def gap(parts):
    """Mean over models of (answer - solution) / answer, in percent."""
    out = []
    for m in MODELS:
        got = [rows[p, m] for rows, pids in parts for p in pids if (p, m) in rows]
        answer = sum(a for a, _ in got)
        solution = sum(s for _, s in got)
        out.append(100 * (answer - solution) / answer)
    return sum(out) / len(out)


def main():
    data = Path(sys.argv[1]) / "data"
    labels = load(data / "pipeline_labels.json")
    released, cleaned, dropped = [], [], []
    for stage, source in (("stage_a", "candidate_problems_1000.json"),
                          ("stage_b", "candidate_problems_3000.json")):
        answers = {p["post_neurips_id"]: (p.get("answer") or "").strip().lower()
                   for p in load(data / stage / source)}
        rows = score_rows(data, stage)
        hard = [r["pid"] for r in labels
                if r["stage"] == stage and r["in_numina_hard_guess"]]
        bad = [p for p in hard if answers[p] in PLACEHOLDERS]
        released.append((rows, hard))
        cleaned.append((rows, [p for p in hard if p not in set(bad)]))
        dropped.append(bad)

    got = [
        ("Problems, as released", sum(len(p) for _, p in released), 881),
        ("Placeholder answers, stage A", len(dropped[0]), 0),
        ("Placeholder answers, stage B", len(dropped[1]), 98),
        ("Gap %, as released", round(gap(released), 2), 21.35),
        ("Gap %, placeholders removed", round(gap(cleaned), 2), 19.82),
        ("Stage A vs B, as released (pp)",
         round(abs(gap(released[:1]) - gap(released[1:])), 2), 0.21),
        ("Stage A vs B, placeholders removed (pp)",
         round(abs(gap(cleaned[:1]) - gap(cleaned[1:])), 2), 1.83),
    ]
    failed = False
    for name, value, expected in got:
        ok = value == expected
        failed |= not ok
        print(f"{'PASS' if ok else 'FAIL'}  {name:<41} {value:>6}  (expected {expected})")
    Path("placeholder_ids_stage_b.txt").write_text("\n".join(sorted(dropped[1])) + "\n")
    print("RESULT:", "FAIL" if failed else "PASS")
    return failed


if __name__ == "__main__":
    sys.exit(main())
