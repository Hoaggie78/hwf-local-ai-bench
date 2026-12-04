#!/usr/bin/env python3
"""Turns results/results.csv into RESULTS.md: one row per machine + model, with plain-English verdicts."""
import csv
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASK_NAMES = {"emails": "Sort 50 emails", "document": "Summarise a lease", "invoices": "Read 10 invoices"}


def verdict(task, row):
    secs = float(row["per_item_s"] or 0)
    ok = row["passed"] == "yes"
    if not ok:
        return "not accurate enough"
    if task == "emails":
        return "fine" if secs <= 10 else "works, slow"
    if task == "document":
        return "fine" if secs <= 120 else "works, slow"
    return "fine" if secs <= 20 else "works, slow"


def main():
    rows = list(csv.DictReader((ROOT / "results" / "results.csv").open()))
    groups = OrderedDict()
    for r in rows:
        groups.setdefault((r["machine"], r["memory_gb"], r["engine"], r["model"]), {})[r["task"]] = r
    lines = [
        "# Results",
        "",
        "*Generated from `results/results.csv` by `bench/table.py`. Every row is dated; local AI changes fast, so re-run "
        "before relying on an old row.*",
        "",
        "| Date | Computer | Memory | App | Model | Sort 50 emails | Summarise a lease | Read 10 invoices | First reply |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for (mach, mem, eng, model), tasks in groups.items():
        def cell(t):
            r = tasks.get(t)
            if not r:
                return "not run"
            total = float(r["total_s"])
            took = f"{total / 60:.1f} min" if total >= 90 else f"{total:.0f} s"
            return f"{verdict(t, r)}: {took}, score {float(r['score']):.0%}"
        any_row = next(iter(tasks.values()))
        lines.append(f"| {any_row['date']} | {mach} | {mem} GB | {eng} | {model} | {cell('emails')} | {cell('document')} "
                     f"| {cell('invoices')} | {any_row['cold_s']} s |")
    lines += [
        "",
        "**How to read it:** *fine* means accurate and quick enough to use every day; *works, slow* means accurate but you'll "
        "wait; *not accurate enough* means it failed the answer check. \"First reply\" is the wait for the very first answer "
        "(loading the model), which happens once per session.",
        "",
        "Pass marks: emails 80% correct; lease summary keeps at least 4 of 5 key facts (rent, due date, late fee, end date, "
        "notice period); invoices 9 of 10 exactly right (vendor, date, total).",
        "",
    ]
    (ROOT / "RESULTS.md").write_text("\n".join(lines))
    print(f"wrote RESULTS.md ({len(groups)} rows)")


if __name__ == "__main__":
    main()
