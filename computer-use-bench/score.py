#!/usr/bin/env python3
"""Deterministic scorer. No model judge.
  score.py run <run_dir> <key.json>   -> writes <run_dir>/score.json
  score.py summarise <results_stamp_dir> -> summary.json, summary.md, appends history.csv
"""
import csv, json, os, re, struct, sys, statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent


def norm(v):
    if isinstance(v, bool):
        return str(v).lower()
    if isinstance(v, (int, float)):
        return str(int(v)) if float(v).is_integer() else str(v)
    s = str(v).strip().casefold().replace("…", "...").replace("’", "'")
    s = re.sub(r"\s+", " ", s).strip(" .")
    return str(int(s)) if re.fullmatch(r"\d+", s) else s


def same(a, b):
    if isinstance(b, list):
        if not isinstance(a, list):
            return False
        return sorted(norm(x) for x in a) == sorted(norm(x) for x in b)
    return not isinstance(a, list) and norm(a) == norm(b)


def extract_json(text):
    """Last fenced json block, else last balanced top-level object that parses."""
    for m in reversed(re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S)):
        try:
            return json.loads(m)
        except Exception:
            pass
    for start in [i for i, c in enumerate(text) if c == "{"][::-1]:
        depth = 0
        for j in range(start, len(text)):
            depth += (text[j] == "{") - (text[j] == "}")
            if depth == 0:
                try:
                    return json.loads(text[start:j + 1])
                except Exception:
                    break
    return None


def png_ok(p):
    try:
        b = Path(p).read_bytes()
        if len(b) < 10_000 or b[:8] != b"\x89PNG\r\n\x1a\n":
            return False
        w, h = struct.unpack(">II", b[16:24])
        return w > 100 and h > 100
    except Exception:
        return False


def score_run(run_dir, key_path):
    run_dir = Path(run_dir)
    key = json.loads(Path(key_path).read_text())
    text = (run_dir / "report.txt").read_text() if (run_dir / "report.txt").exists() else ""
    rep = extract_json(text)
    out = {"json_valid": False, "facts_ok": 0, "facts_total": len(key["facts"]),
           "defects_found": 0, "defects_total": len(key["defects"]),
           "false_defects": 0, "false_defect_ids": [], "screenshots_ok": 0,
           "screenshots_expected": 2 if "reportscout" in str(key_path) else 1, "tool_used": None}
    shots = sorted(p.name for p in run_dir.glob("*.png"))
    out["screenshots_ok"] = sum(png_ok(run_dir / n) for n in shots)
    if isinstance(rep, dict) and isinstance(rep.get("facts"), dict) and isinstance(rep.get("defects"), list) \
            and isinstance(rep.get("screenshots"), list) and "tool_used" in rep:
        out["json_valid"] = True
        out["tool_used"] = str(rep["tool_used"])[:80]
        out["facts_ok"] = sum(1 for k, v in key["facts"].items() if k in rep["facts"] and same(rep["facts"][k], v))
        ids = set()
        for d in rep["defects"]:
            e = d.get("element") if isinstance(d, dict) else str(d)
            if e:
                ids.add(str(e).strip().lstrip("#").casefold())
        want = {x.casefold() for x in key["defects"]}
        out["defects_found"] = len(want & ids)
        if want or key.get("traps") is not None:
            false = sorted(ids - want)
            if "reportscout" in str(key_path):
                false = []  # free-form element descriptions, not id-matchable
            out["false_defect_ids"] = false
            out["false_defects"] = len(false)
    # quality 0..1: facts 50%, defects 30% (if any), screenshots 10%, json 10%, minus 0.05 per false defect
    parts = [(0.5, out["facts_ok"] / max(1, out["facts_total"])),
             (0.1, 1.0 if out["json_valid"] else 0.0),
             (0.1, min(1.0, out["screenshots_ok"] / out["screenshots_expected"]))]
    if out["defects_total"]:
        parts.append((0.3, out["defects_found"] / out["defects_total"]))
    else:
        parts.append((0.3, 1.0))
    q = sum(w * s for w, s in parts) - 0.05 * out["false_defects"]
    out["quality"] = round(max(0.0, q), 3)
    (run_dir / "score.json").write_text(json.dumps(out, indent=1))
    return out


def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


def fmt(x, nd=2, pre=""):
    return "n/a" if x is None else f"{pre}{x:.{nd}f}" if isinstance(x, float) else f"{pre}{x}"


def summarise(stamp_dir):
    stamp_dir = Path(stamp_dir)
    rows = []
    for d in sorted(stamp_dir.iterdir()):
        if d.is_dir() and (d / "meta.json").exists():
            m = json.loads((d / "meta.json").read_text())
            s = json.loads((d / "score.json").read_text()) if (d / "score.json").exists() else {}
            rows.append({**m, **s})
    groups = {}
    for r in rows:
        groups.setdefault((r["model"], r["job"]), []).append(r)
    summ = []
    for (model, job), rs in sorted(groups.items()):
        # failure = runner failure, invalid JSON, or no valid screenshot
        ok = [r for r in rs if r.get("status") == "ok" and r.get("json_valid") and r.get("screenshots_ok", 0) > 0]
        fails = len(rs) - len(ok)
        tok = [r.get("tokens_total") for r in rs if r.get("tokens_total") is not None]
        costs = [r.get("cost_usd") for r in rs if r.get("cost_usd") is not None]
        dsum = sum(r.get("defects_total", 0) for r in rs)
        summ.append({
            "model": model, "job": job, "runs": len(rs), "failures": fails,
            "quality_median": med([r.get("quality", 0.0) for r in rs]),
            "defect_recall": (sum(r.get("defects_found", 0) for r in rs) / dsum) if dsum else None,
            "false_positives_total": sum(r.get("false_defects", 0) for r in rs),
            "seconds_median": med([r.get("wall_s") for r in rs]),
            "tokens_median": med(tok), "cost_usd_median": med(costs) if costs else None,
            "cost_note": "" if costs else "price unknown",
            "tools": sorted({(r.get("tool_used") or "?")[:28] for r in rs}),
        })
    (stamp_dir / "summary.json").write_text(json.dumps(summ, indent=1))
    lines = [f"# Computer-use benchmark {stamp_dir.name}", "",
             "Costs are notional (subscription plans). Quality 0-1: facts 50%, defects 30%, screenshots 10%, JSON 10%, minus 0.05 per false defect.", "",
             "| model | job | runs | failures | median quality | defect recall | false positives | median s | median tokens | median cost | tools |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in summ:
        cost = fmt(s["cost_usd_median"], 3, "$") if s["cost_usd_median"] is not None else "price unknown"
        lines.append(f"| {s['model']} | {s['job']} | {s['runs']} | {s['failures']} | {fmt(s['quality_median'])} | "
                     f"{fmt(s['defect_recall'])} | {s['false_positives_total']} | {fmt(s['seconds_median'], 0)} | "
                     f"{fmt(s['tokens_median'], 0)} | {cost} | {', '.join(s['tools'])} |")
    (stamp_dir / "summary.md").write_text("\n".join(lines) + "\n")
    hist = HERE / "history.csv"
    new = not hist.exists()
    with hist.open("a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["stamp", "model", "job", "runs", "failures", "quality_median", "defect_recall",
                        "false_positives_total", "seconds_median", "tokens_median", "cost_usd_median"])
        for s in summ:
            w.writerow([stamp_dir.name, s["model"], s["job"], s["runs"], s["failures"], s["quality_median"],
                        s["defect_recall"], s["false_positives_total"], s["seconds_median"],
                        s["tokens_median"], s["cost_usd_median"]])
    return "\n".join(lines)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        print(json.dumps(score_run(sys.argv[2], sys.argv[3])))
    else:
        print(summarise(sys.argv[2]))
