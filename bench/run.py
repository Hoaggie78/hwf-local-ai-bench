#!/usr/bin/env python3
"""Business-task benchmark for local AI: "will my computer do it?"

Runs three made-up business tasks against any local model server with an OpenAI-compatible API
(LM Studio, Ollama, llama.cpp server, Kindi), times them, checks the answers, and appends to results/results.csv.

    python3 bench/run.py --model google/gemma-4-26b-a4b                      # LM Studio on this machine
    python3 bench/run.py --base http://127.0.0.1:11434/v1 --model qwen3:8b    # Ollama
    python3 bench/run.py --base http://127.0.0.1:8093/v1 --model bonsai25-27b # Kindi

Nothing leaves the machine: requests only go to --base (default: LM Studio on localhost).
"""
import argparse
import csv
import datetime as dt
import json
import platform
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bench"))
import testdata  # noqa: E402

RESULTS = ROOT / "results" / "results.csv"
FIELDS = ["date", "machine", "memory_gb", "os", "engine", "model", "task", "items", "score", "passed",
          "cold_s", "total_s", "per_item_s", "out_tokens", "tokens_per_s", "notes"]


def machine():
    """Chip/CPU and memory, without anything personal (no hostname, no user name)."""
    sysname = platform.system()
    chip, mem = platform.processor() or platform.machine(), 0
    try:
        if sysname == "Darwin":
            chip = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()
            mem = int(subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True).stdout) // 2**30
        elif sysname == "Linux":
            for line in open("/proc/cpuinfo"):
                if line.startswith("model name"):
                    chip = line.split(":", 1)[1].strip(); break
            mem = int(open("/proc/meminfo").readline().split()[1]) // 2**20
        elif sysname == "Windows":
            mem = int(subprocess.run(["powershell", "-c", "(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory"],
                                     capture_output=True, text=True).stdout) // 2**30
    except Exception:
        pass
    gpu = ""
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
                             capture_output=True, text=True, timeout=5).stdout.strip()
        if out:
            gpu = " + " + out.replace("\n", " + ")
    except Exception:
        pass
    os_name = f"{sysname} {platform.mac_ver()[0] or platform.release()}"
    return chip + gpu, mem, os_name


REASONING = {"effort": "none", "extra": 0}


def chat(base, model, messages, max_tokens, timeout):
    payload = {"model": model, "messages": messages, "temperature": 0, "max_tokens": max_tokens + REASONING["extra"]}
    if REASONING["effort"] != "default":
        payload["reasoning_effort"] = REASONING["effort"]   # thinking models: "none" answers directly
    if REASONING["effort"] == "none":
        # Some servers (LM Studio with Qwen) ignore reasoning_effort; this switch in the chat template turns thinking off.
        payload["chat_template_kwargs"] = {"enable_thinking": False}
    body = json.dumps(payload).encode()
    req = urllib.request.Request(base.rstrip("/") + "/chat/completions", data=body,
                                 headers={"Content-Type": "application/json"})
    t = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        out = json.loads(r.read())
    elapsed = time.time() - t
    text = out["choices"][0]["message"].get("content") or ""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()   # drop visible reasoning if a model emits it
    usage = out.get("usage") or {}
    return text, elapsed, usage.get("completion_tokens") or 0


SYSTEM = "You are a careful assistant for a small business. Answer exactly in the format asked, with no extra words."


def task_emails(base, model, timeout):
    items = json.loads((ROOT / "data" / "emails.json").read_text())
    correct, times, toks = 0, [], 0
    for it in items:
        prompt = (f"Sort this email into one priority.\n{testdata.PRIORITY_RULES}\n\n"
                  f"Subject: {it['subject']}\n{it['body']}\n\nAnswer with only P1, P2, P3 or P4.")
        text, s, n = chat(base, model, [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}], 400, timeout)
        times.append(s); toks += n
        m = re.search(r"\bP[1-4]\b", text.upper())
        correct += bool(m and m.group(0) == it["label"])
    score = correct / len(items)
    return {"items": len(items), "score": round(score, 3), "passed": score >= 0.8, "times": times, "tokens": toks,
            "notes": f"{correct}/{len(items)} correct; pass at 80%"}


def task_document(base, model, timeout):
    text = (ROOT / "data" / "lease.txt").read_text()
    facts = json.loads((ROOT / "data" / "lease_facts.json").read_text())
    prompt = ("Summarise this lease for the business owner in 8 bullet points or fewer. Include the money, the dates "
              "and the deadlines exactly as written.\n\n" + text)
    out, s, n = chat(base, model, [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}], 1500, timeout)
    low = out.lower()
    found = [f[0] for f in facts if any(a.lower() in low for a in f[2])]
    return {"items": 1, "score": round(len(found) / len(facts), 3), "passed": len(found) >= 4, "times": [s], "tokens": n,
            "notes": f"{len(found)}/{len(facts)} key facts kept ({', '.join(found) or 'none'}); {len(text.split())}-word document; pass at 4"}


def norm_total(v):
    return re.sub(r"[^0-9.]", "", str(v)).rstrip("0").rstrip(".") if v is not None else ""


def task_invoices(base, model, timeout):
    items = json.loads((ROOT / "data" / "invoices.json").read_text())
    correct, times, toks = 0, [], 0
    for it in items:
        prompt = ('Extract these fields from the invoice as JSON: {"vendor": "...", "date": "YYYY-MM-DD", "total": "0.00"}. '
                  "The total is the amount due. Return only the JSON.\n\n" + it["text"])
        text, s, n = chat(base, model, [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}], 600, timeout)
        times.append(s); toks += n
        try:
            got = json.loads(re.search(r"\{.*\}", text, re.S).group(0))
            a = it["answer"]
            ok = (got.get("vendor", "").strip().lower() == a["vendor"].lower() and got.get("date") == a["date"]
                  and norm_total(got.get("total")) == norm_total(a["total"]))
        except Exception:
            ok = False
        correct += ok
    score = correct / len(items)
    return {"items": len(items), "score": round(score, 3), "passed": correct >= 9, "times": times, "tokens": toks,
            "notes": f"{correct}/{len(items)} invoices exactly right (vendor, date, total); pass at 9"}


TASKS = {"emails": task_emails, "document": task_document, "invoices": task_invoices}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="http://127.0.0.1:1234/v1", help="OpenAI-compatible server (default LM Studio)")
    ap.add_argument("--model", required=True)
    ap.add_argument("--engine", default="", help="label for the results table, e.g. 'LM Studio (MLX)', 'Ollama', 'Kindi 0.9'")
    ap.add_argument("--tasks", default="emails,document,invoices")
    ap.add_argument("--notes", default="", help="settings worth recording, e.g. quantisation")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--reasoning", default="none", help='thinking models: none (default, answer directly), low, medium, high, or "default" to send nothing')
    ap.add_argument("--think-tokens", type=int, default=0,
                    help="extra output tokens per answer for models that think before answering even when told not to")
    args = ap.parse_args()
    REASONING["effort"] = args.reasoning
    REASONING["extra"] = args.think_tokens
    testdata.write_all()
    chip, mem, os_name = machine()
    engine = args.engine or ("LM Studio" if ":1234" in args.base else "Ollama" if ":11434" in args.base else
                             "Kindi" if ":8093" in args.base else "OpenAI-compatible server")
    # Cold start: the first request loads the model (if the server loads on demand) and fills caches.
    _, cold, _ = chat(args.base, args.model, [{"role": "user", "content": "Reply with OK."}], 400, args.timeout)
    RESULTS.parent.mkdir(exist_ok=True)
    new = not RESULTS.exists()
    with RESULTS.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        for name in [t.strip() for t in args.tasks.split(",") if t.strip()]:
            print(f"running {name} ...", flush=True)
            r = TASKS[name](args.base, args.model, args.timeout)
            total = sum(r["times"])
            row = {"date": dt.date.today().isoformat(), "machine": chip, "memory_gb": mem, "os": os_name,
                   "engine": engine, "model": args.model, "task": name, "items": r["items"], "score": r["score"],
                   "passed": "yes" if r["passed"] else "no", "cold_s": round(cold, 1), "total_s": round(total, 1),
                   "per_item_s": round(total / max(1, r["items"]), 2), "out_tokens": r["tokens"],
                   "tokens_per_s": round(r["tokens"] / total, 1) if total and r["tokens"] else "",
                   "notes": "; ".join(x for x in [r["notes"], f"reasoning: {args.reasoning}",
                                                     f"think tokens: +{args.think_tokens}" if args.think_tokens else "", args.notes] if x)}
            w.writerow(row)
            print(f"  {name}: score {row['score']} ({row['passed']}), {row['total_s']} s total, {row['per_item_s']} s each. {r['notes']}")


if __name__ == "__main__":
    main()
