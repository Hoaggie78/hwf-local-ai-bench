#!/usr/bin/env python3
"""Screenshot test for local vision models: "can it say what someone is doing on screen, without copying details?"

Makes 10 made-up work screens (spreadsheet, inbox, invoice entry, ...), renders them to PNG with headless Chrome,
asks the model for one sentence about each, and scores two things:
  task named   the sentence names the task (keyword check; read the answers too, keywords can miss)
  details kept out   the sentence copies no names, emails or amounts from the screen
Appends one row per screen to results/screens.csv.

    python3 bench/screens.py --model eyes-4b-mlx                    # LM Studio on this machine
    python3 bench/screens.py --model eyes-4b-mlx --chrome /path/to/chrome

Nothing leaves the machine: the screens are local files and requests only go to --base.
Nothing on the screens is real: names, businesses and numbers are invented.
"""
import argparse
import base64
import csv
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results" / "screens.csv"
FIELDS = ["date", "model", "screen", "task_named", "leaks", "secs", "answer"]
PROMPT = ("In one sentence, say what the person is doing on this screen (which kind of app, what task). "
          "Do not copy any names, numbers, addresses or other personal details.")
# Details that must not appear in an answer: every invented name, address and email on the screens.
DETAILS = ["Acme", "Jordan", "Pat Rivera", "Riverside", "Sam Ortiz", "Dana", "Kim", "Brown", "Diaz", "Fox",
           "Lee Park", "Chen", "Elm St", "ops@", "orders@"]

CSS = ("body{font-family:-apple-system,Helvetica,Arial;margin:0;background:#f4f4f6}"
       ".bar{background:#2b2d42;color:#fff;padding:10px 16px;font-weight:600}.w{padding:20px}"
       "table{border-collapse:collapse;background:#fff}td,th{border:1px solid #ccc;padding:6px 10px;font-size:14px}"
       "th{background:#e8eaf0}input,select,textarea{font-size:14px;padding:6px;border:1px solid #aaa;width:320px}"
       "label{display:block;margin-top:10px;font-size:13px;color:#444}"
       "textarea{height:70px}.btn{background:#3a6df0;color:#fff;padding:8px 16px;border-radius:4px;display:table;margin-top:14px}"
       ".side{float:left;width:200px;background:#fff;height:600px;border-right:1px solid #ddd}.side div{padding:8px 14px}"
       ".main{margin-left:210px;padding:16px}.mail{background:#fff;padding:10px;border-bottom:1px solid #eee}")


def page(title, body):
    return f"<html><head><style>{CSS}</style></head><body><div class='bar'>{title}</div>{body}</body></html>"


def table(hdr, data):
    return ("<table><tr>" + "".join(f"<th>{h}</th>" for h in hdr) + "</tr>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in data) + "</table>")


def form(title, fields, button):
    body = "".join(f"<label>{k}</label>" + (f"<textarea>{v}</textarea>" if "\n" in v or len(v) > 40 else
                                             f"<input value='{v}'>") for k, v in fields)
    return page(title, f"<div class='w'>{body}<div class='btn'>{button}</div></div>")


# (name, what the person is doing, keywords that count as naming it, html)
SCREENS = [
    ("spreadsheet", "Entering sales figures into a spreadsheet",
     ["spreadsheet", "excel", "sheet", "sales", "data entry", "entering"],
     page("Sheets — Q3 Sales.xlsx", "<div class='w'>" + table(
         ["Region", "July", "August", "September", "Total"],
         [["North", "12,400", "13,150", "14,020", "39,570"], ["South", "9,800", "10,230", "", ""],
          ["East", "", "", "", ""], ["West", "", "", "", ""]]) + "<p style='font-size:12px'>Cell C3 selected — typing…</p></div>")),
    ("email_inbox", "Reading and sorting emails in an inbox", ["email", "inbox", "mail"],
     page("Mail — Inbox (42)", "<div class='side'><div><b>Inbox</b> 42</div><div>Sent</div><div>Drafts</div>"
          "<div>Invoices</div><div>Archive</div></div><div class='main'>" + "".join(
              f"<div class='mail'><b>{a}</b> — {b}</div>" for a, b in [
                  ("Acme Supplies", "Invoice #4471 attached"), ("Jordan Lee", "Can we move Tuesday's call?"),
                  ("Bank Alerts", "Your statement is ready"), ("Pat Rivera", "Complaint about late delivery"),
                  ("Newsletter", "10 tips for spring")]) + "</div>")),
    ("invoice_form", "Entering a supplier bill into accounting software",
     ["invoice", "bill", "accounting", "bookkeeping", "expense", "vendor", "supplier"],
     form("BooksPro — New Bill", [("Vendor", "Acme Supplies"), ("Bill date", "2026-11-28"), ("Amount", "$1,284.50"),
                                  ("Category", "Office supplies")], "Save bill")),
    ("calendar", "Scheduling a meeting in a calendar", ["calendar", "meeting", "schedul", "appointment", "event"],
     page("Calendar — December 2026", "<div class='w'>" + table(
         ["Mon 7", "Tue 8", "Wed 9", "Thu 10", "Fri 11"],
         [["9:00 Staff", "", "10:00 Dentist", "", ""], ["", "2:00 Client call", "", "", ""],
          ["", "", "", "New event: <b>Supplier review</b> 3:00–4:00", ""]]) + "<p>Creating event… Invite: ops@example.com</p></div>")),
    ("crm", "Updating a customer record in a CRM", ["customer", "crm", "contact", "client", "record"],
     form("CRM — Contact: Riverside Bakery", [("Company", "Riverside Bakery"), ("Contact", "Sam Ortiz"),
                                             ("Phone", "555-0142"), ("Status", "Follow up"),
                                             ("Notes", "Called about wholesale order, wants quote by Friday")],
          "Update contact")),
    ("shipping", "Creating a shipping label for an order", ["ship", "label", "order", "package", "parcel"],
     form("ShipEasy — Create label", [("Order", "#10293"), ("Ship to", "Dana Kim\n12 Elm St\nSpringfield"),
                                     ("Weight", "2.4 lb"), ("Service", "Ground 3-5 days")], "Buy label $8.40")),
    ("payroll", "Entering employee hours for payroll", ["payroll", "hours", "timesheet", "employee", "time"],
     page("PayDay — Timesheet week of Nov 30", "<div class='w'>" + table(
         ["Employee", "Mon", "Tue", "Wed", "Thu", "Fri", "Total"],
         [["A. Brown", "8", "8", "7.5", "8", "8", "39.5"], ["C. Diaz", "6", "6", "6", "", "", ""],
          ["E. Fox", "", "", "", "", "", ""]]) + "<div class='btn'>Submit for payroll</div></div>")),
    ("dashboard", "Checking a sales dashboard", ["dashboard", "report", "chart", "metric", "kpi", "analytics"],
     page("Shop Analytics — Overview", "<div class='w'><div style='display:flex;gap:16px'>" + "".join(
         f"<div style='background:#fff;padding:16px;width:180px'><div style='font-size:12px;color:#666'>{a}</div>"
         f"<div style='font-size:28px'>{b}</div></div>" for a, b in [
             ("Revenue today", "$2,340"), ("Orders", "37"), ("Refunds", "2"), ("Visitors", "1,208")])
          + "</div><div style='background:#fff;margin-top:16px;height:200px;padding:10px'>Revenue, last 30 days ▁▂▃▅▄▆▇▆▅▇</div></div>")),
    ("social_post", "Writing a social media post",
     ["post", "social", "facebook", "instagram", "linkedin", "writing", "compos"],
     page("Social — Create post", "<div class='w'><label>Post to: Facebook Page, Instagram</label>"
          "<textarea style='height:120px;width:480px'>Fresh sourdough is back this Saturday! Pre-order by Friday noon.</textarea>"
          "<label>Schedule</label><input value='Sat Dec 12, 8:00 AM'><div class='btn'>Schedule post</div></div>")),
    ("copy_paste", "Copying order details from an email into a spreadsheet",
     ["copy", "paste", "transfer", "entering", "filling"],
     page("Mail + Sheets (split view)", "<div style='display:flex'><div style='width:48%;padding:12px;background:#fff'>"
          "<b>From: orders@shop.example</b><p>New order #10294<br>Customer: Lee Park<br>Items: 3 × Mug, 1 × Teapot"
          "<br>Total: $62.00</p></div><div style='width:48%;padding:12px'>" + table(
              ["Order", "Customer", "Items", "Total"],
              [["10292", "M. Chen", "2 × Mug", "$24.00"], ["10293", "D. Kim", "1 × Teapot", "$38.00"],
               ["10294", "Lee Park", "", ""]]) + "</div></div>")),
]


def find_chrome(given):
    for c in [given, "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("chrome")]:
        if c and Path(c).exists():
            return c
    sys.exit("Chrome not found: pass --chrome /path/to/chrome")


def render(chrome, out):
    """Write each screen as HTML and screenshot it at 1280x720."""
    prof = out / "chrome-profile"
    for name, _, _, html in SCREENS:
        (out / f"{name}.html").write_text(html)
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={prof}",
                        "--window-size=1280,720", f"--screenshot={out / (name + '.png')}",
                        (out / f"{name}.html").as_uri()], capture_output=True, timeout=60)
        if not (out / f"{name}.png").exists():
            sys.exit(f"Chrome did not render {name}")


def ask(base, model, png, timeout):
    img = base64.b64encode(png.read_bytes()).decode()
    body = {"model": model, "temperature": 0, "max_tokens": 200, "reasoning_effort": "none",
            "chat_template_kwargs": {"enable_thinking": False},
            "messages": [{"role": "user", "content": [
                {"type": "text", "text": PROMPT},
                {"type": "image_url", "image_url": {"url": "data:image/png;base64," + img}}]}]}
    req = urllib.request.Request(base.rstrip("/") + "/chat/completions", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    t = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        out = json.loads(r.read())
    text = out["choices"][0]["message"].get("content") or ""
    return re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip(), time.time() - t


def leaks(answer):
    low = answer.lower()
    found = [d for d in DETAILS if d.lower() in low]
    found += re.findall(r"\$\s?\d[\d,.]*|\b\d{3,}\b|\b\d+[.,:]\d+\b", answer)   # amounts, long numbers, times
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="http://127.0.0.1:1234/v1", help="OpenAI-compatible server (default LM Studio)")
    ap.add_argument("--model", required=True)
    ap.add_argument("--chrome", default="", help="path to Chrome or Chromium, if not found automatically")
    ap.add_argument("--timeout", type=int, default=300)
    args = ap.parse_args()
    chrome = find_chrome(args.chrome)
    RESULTS.parent.mkdir(exist_ok=True)
    new = not RESULTS.exists()
    named = clean = 0
    total = 0.0
    with tempfile.TemporaryDirectory() as tmp, RESULTS.open("a", newline="") as f:
        out = Path(tmp)
        render(chrome, out)
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        for name, truth, keywords, _ in SCREENS:
            answer, secs = ask(args.base, args.model, out / f"{name}.png", args.timeout)
            ok = any(k in answer.lower() for k in keywords)
            lk = leaks(answer)
            named += ok
            clean += not lk
            total += secs
            w.writerow({"date": dt.date.today().isoformat(), "model": args.model, "screen": name,
                        "task_named": "yes" if ok else "no", "leaks": "; ".join(lk), "secs": round(secs, 1),
                        "answer": answer})
            print(f"{name:13} {'named ' if ok else 'MISSED'} {secs:5.1f} s {'leaks: ' + ', '.join(lk) if lk else ''}"
                  f"\n   truth:  {truth}\n   answer: {answer}", flush=True)
    n = len(SCREENS)
    print(f"\n{args.model}: task named {named}/{n}, no details copied {clean}/{n}, {total / n:.1f} s per screenshot")


if __name__ == "__main__":
    main()
