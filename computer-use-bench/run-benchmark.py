#!/usr/bin/env python3
"""Run the computer-use benchmark. See README.md. Sequential; one ReportScout instance at a time."""
import argparse, json, os, shutil, signal, socket, subprocess, sys, tempfile, time, urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAYWRIGHT = os.environ.get("CU_PLAYWRIGHT", str(Path.home() / "gitrepos/06_apps-utilities/01_desktop-apps/report-scout/node_modules/playwright-core"))
CHROME = os.environ.get("CU_CHROME", str(Path.home() / "Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell"))
RS_BIN = os.environ.get("CU_REPORTSCOUT", "/Applications/ReportScout.app/Contents/MacOS/ReportScout")
TIMEOUT = int(os.environ.get("CU_TIMEOUT", "600"))
ALIAS = {"web": "web", "electron": "electron"}


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def start_web():
    port = free_port()
    d = Path(tempfile.mkdtemp(prefix="cu-web-"))
    shutil.copy(HERE / "fixtures/web-fixture.html", d / "index.html")  # key is never served
    p = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "-d", str(d)],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    return {"URL": f"http://127.0.0.1:{port}/index.html"}, (p, d)


def start_electron():
    port, d = free_port(), Path(tempfile.mkdtemp(prefix="cu-rs-"))
    env = {k: v for k, v in os.environ.items() if k != "ELECTRON_RUN_AS_NODE"}
    p = subprocess.Popen([RS_BIN, f"--remote-debugging-port={port}", "--use-mock-keychain",
                          "--report-scout-check", f"--report-scout-data={d}"],
                         stdout=open(d / "app.log", "w"), stderr=subprocess.STDOUT, env=env, start_new_session=True)
    for _ in range(60):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=1)
            break
        except Exception:
            time.sleep(1)
    else:
        raise RuntimeError("ReportScout CDP endpoint did not answer")
    time.sleep(10)  # let the first scan populate the list
    return {"CDP": f"http://127.0.0.1:{port}"}, (p, d)


def stop(handle):
    p, d = handle
    try:
        os.killpg(p.pid, signal.SIGTERM) if p.pid else None
    except Exception:
        p.terminate()
    try:
        p.wait(10)
    except Exception:
        p.kill()
    shutil.rmtree(d, ignore_errors=True)


def build_prompt(job, vars_):
    text = (HERE / "prompts/common.md").read_text() + "\n" + (HERE / job["prompt"]).read_text()
    vars_ = {**vars_, "PLAYWRIGHT": PLAYWRIGHT, "CHROME": CHROME}
    for k, v in vars_.items():
        text = text.replace("{" + k + "}", v)
    return text


def run_model(m, prompt, work, logfile):
    t0 = time.time()
    if m["runner"] == "claude":
        cmd = ["claude", "-p", prompt, "--model", m["model"], "--output-format", "json", "--allowedTools", "Bash,Read,Write",
               "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}', "--disable-slash-commands"]
        env = {**os.environ, "CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1"}
    else:
        cmd = ["codex", "exec", "--ephemeral", "--skip-git-repo-check", "-m", m["model"], "-C", str(work), "--json",
               "-o", str(work / "report.txt"), prompt]
        env = os.environ
    full = ["perl", "-e", f"alarm {TIMEOUT}; exec @ARGV"] + cmd
    with open(logfile, "w") as lf:
        proc = subprocess.Popen(full, cwd=work, stdin=subprocess.DEVNULL, stdout=lf, stderr=subprocess.STDOUT,
                                env=env, start_new_session=True)
        rc = proc.wait()
        try:
            os.killpg(proc.pid, signal.SIGKILL)  # reap stray MCP children
        except Exception:
            pass
    return rc, time.time() - t0


def parse_usage(m, logfile, work, prices):
    meta = {"tokens_in": None, "tokens_out": None, "tokens_cached": None, "tokens_total": None, "cost_usd": None}
    raw = Path(logfile).read_text(errors="replace")
    if m["runner"] == "claude":
        try:
            j = json.loads(raw[raw.index("{"):])
        except Exception:
            return meta
        (work / "report.txt").write_text(j.get("result") or "")
        u = j.get("usage", {})
        cached = (u.get("cache_read_input_tokens") or 0)
        cin = u.get("input_tokens", 0) + (u.get("cache_creation_input_tokens") or 0)
        meta.update(tokens_in=cin + cached, tokens_out=u.get("output_tokens"), tokens_cached=cached,
                    cost_usd=j.get("total_cost_usd"))
        meta["tokens_total"] = (meta["tokens_in"] or 0) + (meta["tokens_out"] or 0)
        meta["is_error"] = j.get("is_error")
        return meta
    tin = tout = tc = 0
    seen = False
    for line in raw.splitlines():
        try:
            e = json.loads(line)
        except Exception:
            continue
        if e.get("type") == "turn.completed" and isinstance(e.get("usage"), dict):
            u = e["usage"]
            tin += u.get("input_tokens", 0); tout += u.get("output_tokens", 0); tc += u.get("cached_input_tokens", 0)
            seen = True
    if seen:
        meta.update(tokens_in=tin, tokens_out=tout, tokens_cached=tc, tokens_total=tin + tout)
        p = prices.get(m["model"]) or {}
        if p.get("input") is not None and p.get("output") is not None:
            meta["cost_usd"] = ((tin - tc) * p["input"] + tc * (p.get("cached_input") or p["input"]) + tout * p["output"]) / 1e6
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="haiku,terra,luna")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--jobs", default="web,electron")
    ap.add_argument("--stamp", default=datetime.now().strftime("%Y-%m-%d-%H%M"))
    a = ap.parse_args()
    models = json.loads((HERE / "models.json").read_text())
    jobs = json.loads((HERE / "jobs.json").read_text())
    prices = json.loads((HERE / "prices.json").read_text())
    out = HERE / "results" / a.stamp
    out.mkdir(parents=True, exist_ok=False)
    for jn in a.jobs.split(","):
        for mn in a.models.split(","):
            for rep in range(1, a.reps + 1):
                name = f"{mn}-{jn}-{rep}"
                rdir = out / name
                rdir.mkdir()
                work = Path(tempfile.mkdtemp(prefix="cu-run-"))
                print(f"[{datetime.now():%H:%M:%S}] {name}", flush=True)
                handle = None
                meta = {"model": mn, "model_id": models[mn]["model"], "job": jn, "rep": rep, "status": "ok"}
                try:
                    vars_, handle = start_web() if jn == "web" else start_electron()
                    prompt = build_prompt(jobs[jn], vars_)
                    rc, wall = run_model(models[mn], prompt, work, rdir / "run.log")
                    meta.update(wall_s=round(wall, 1), exit_code=rc)
                    meta.update(parse_usage(models[mn], rdir / "run.log", work, prices))
                    if rc != 0:
                        meta["status"] = "timeout" if rc in (142, -14) or wall >= TIMEOUT - 1 else f"exit {rc}"
                except Exception as e:
                    meta["status"] = f"runner error: {e}"
                finally:
                    if handle:
                        stop(handle)
                for f in work.iterdir():
                    if f.is_file() and f.stat().st_size < 2_000_000:
                        shutil.copy(f, rdir / f.name)
                shutil.rmtree(work, ignore_errors=True)
                (rdir / "meta.json").write_text(json.dumps(meta, indent=1))
                subprocess.run([sys.executable, str(HERE / "score.py"), "run", str(rdir), str(HERE / jobs[jn]["key"])],
                               stdout=subprocess.DEVNULL)
                s = json.loads((rdir / "score.json").read_text()) if (rdir / "score.json").exists() else {}
                print(f"   {meta['status']} {meta.get('wall_s')}s tokens={meta.get('tokens_total')} quality={s.get('quality')}", flush=True)
    print(subprocess.run([sys.executable, str(HERE / "score.py"), "summarise", str(out)], capture_output=True, text=True).stdout)


if __name__ == "__main__":
    main()
