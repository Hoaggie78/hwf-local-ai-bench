# Local AI Bench: will my computer do it?

**Real timings for real business jobs, on ordinary computers, with AI that runs privately on the machine itself.**

Most local-AI speed charts report "tokens per second". That means nothing to someone running a café or a contractor's
office. This free benchmark answers the question owners actually ask: *if I run AI on my own computer, so my
customers' information never leaves the building, will it be fast enough and good enough for my work?*

*Made by [Hoagie Work Force](https://hoagieworkforce.com), hands-on AI help for small businesses in Humboldt County,
California. All test data is made up.*

---

## Contents

1. [The problem this fixes](#1-the-problem-this-fixes)
2. [What it tests](#2-what-it-tests)
3. [Results](#3-results)
4. [Check your own computer (1 minute)](#4-check-your-own-computer-1-minute)
5. [Run the full test (about 15 minutes)](#5-run-the-full-test-about-15-minutes)
6. [If something goes wrong](#6-if-something-goes-wrong)
7. [Questions people ask](#7-questions-people-ask)
8. [Safety and privacy](#8-safety-and-privacy)
9. [Want it done for you?](#9-want-it-done-for-you)
10. [For builders](#10-for-builders)

---

## 1. The problem this fixes

- Owners worry about putting private information into online AI tools, and that worry keeps many from using AI at
  all ([ICIC](https://icic.org/ai-in-business-report)).
- AI can run on a computer you already own, with nothing sent out. But nobody tells you, in plain terms, whether
  *your* computer is good enough for *your* work.
- Generic speed tables already exist (for example [LocalScore](https://github.com/cjpais/LocalScore) and
  [Jeff Geerling's ai-benchmarks](https://github.com/geerlingguy/ai-benchmarks)). They're great for engineers. This one
  measures business jobs and checks the answers.

---

## 2. What it tests

Three everyday jobs, each with an answer check:

| Job | What the AI gets | Pass mark |
|---|---|---|
| **Sort 50 emails** | 50 made-up emails to a small business; label each P1 (today), P2 (this week), P3 (for information), P4 (junk) | 80% correct |
| **Summarise a lease** | A made-up commercial lease of about 4,500 words | Keeps at least 4 of the 5 facts that matter: rent, due date, late fee, end date, notice period |
| **Read 10 invoices** | 10 made-up supplier invoices | 9 of 10 exactly right: vendor, date, amount due |

It also records the **first-reply wait** (loading the model), which you pay once per session.

It works with any free app that runs AI locally and offers the standard "OpenAI-compatible" connection:
[LM Studio](https://lmstudio.ai), [Ollama](https://ollama.com), llama.cpp's server, and
[Kindi](https://github.com/ahtx/kindi) (built for older and cheaper graphics cards and plain processors).

---

## 3. Results

See **[RESULTS.md](RESULTS.md)**: one row per computer and model, dated, with plain verdicts like "fine", "works,
slow" or "not accurate enough". The raw numbers are in [`results/results.csv`](results/results.csv).

---

## 4. Check your own computer (1 minute)

You need Python 3 (Macs have it; on Windows, install it from [python.org](https://www.python.org/downloads/)).

1. Download this repo: the green **Code** button → **Download ZIP**, then unzip it.
2. Open **Terminal** (Mac) or **PowerShell** (Windows) in that folder.
3. Type `python3 bench/check.py` and press Enter.

It tells you your memory and graphics card and which size of model to try. It installs nothing and sends nothing.

---

## 5. Run the full test (about 15 minutes)

1. Install **LM Studio** (free) from [lmstudio.ai](https://lmstudio.ai), open it, and download the model size
   `check.py` suggested. Use the search inside LM Studio.
2. In LM Studio, open the **Developer** tab and switch the **server** on.
3. In Terminal, in this folder: `python3 bench/run.py --model "the model's name as LM Studio shows it"`
4. When it finishes: `python3 bench/table.py` updates RESULTS.md.

Using **Ollama** instead: `python3 bench/run.py --base http://127.0.0.1:11434/v1 --model qwen3:8b`
Using **Kindi**: `python3 bench/run.py --base http://127.0.0.1:8093/v1 --model bonsai25-27b`

---

## 6. If something goes wrong

| What you see | What it means | What to do |
|---|---|---|
| "Connection refused" | The AI app's server isn't on. | Turn on LM Studio's server (Developer tab), or start Ollama. |
| "model not found" | The name doesn't match. | Copy the model's exact name from LM Studio's list, or run `ollama list`. |
| It runs for a very long time | The model is too big for the computer. | Try the next size down from `check.py`. |
| Scores are low | Small models make more mistakes. | Try a bigger model if your memory allows; that's what the test is for. |

Still stuck? Email **contact@hoagieworkforce.com** or call or text **(707) 502-2302**.

---

## 7. Questions people ask

**Does it cost anything?** No. The apps it tests are free too.

**Will this run on my old office PC?** Run `check.py` and the test. Older NVIDIA cards and plain processors often do
better than people expect, especially with Kindi.

**Is local AI as good as ChatGPT or Claude?** For short, specific jobs like these, often good enough. For long,
open-ended work, the big online models are still stronger. The test shows where your computer lands.

**Can I add my computer's results?** Yes: open a pull request with your new row in `results/results.csv`. Don't
include your name or computer name; the script records only the chip, memory and operating system.

---

## 8. Safety and privacy

- **All test data is made up.** Never put real customer information into a benchmark.
- **Nothing leaves your computer.** The script only talks to the AI app on your own machine (the `--base` address).
- **It records only** the processor, graphics card, memory and operating system: no names, no computer names.

---

## 9. Want it done for you?

Hoagie Work Force can check your computers, set up a private AI computer for your office with staff logins and a
"search our handbook" assistant, and keep it updated. Everything stays in your building.

**[Book a free session](https://hoagieworkforce.com/#contact)** · call or text **(707) 502-2302** · **contact@hoagieworkforce.com**

---

## 10. For builders

| File | What it does |
|---|---|
| `bench/testdata.py` | Writes the made-up test data and answer keys to `data/` (same data every run) |
| `bench/run.py` | Runs the three jobs against any OpenAI-compatible server, scores them, appends to `results/results.csv` |
| `bench/table.py` | Builds `RESULTS.md` from the CSV |
| `bench/screens.py` | Screenshot test for vision models: 10 made-up work screens, one sentence each, scored for naming the task and for copying no names or amounts; appends to `results/screens.csv` |
| `bench/check.py` | "Will my computer do it?" advice from memory and graphics card |

Requests use temperature 0. Visible reasoning in `<think>` tags is removed before scoring. Each row records the
engine, model and the notes you pass with `--notes`, so results can be repeated.

## License

[MIT](LICENSE): free for anyone to use, change and share, including in a business.
