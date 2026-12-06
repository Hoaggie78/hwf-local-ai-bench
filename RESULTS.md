# Results

*Generated from `results/results.csv` by `bench/table.py`. Every row is dated; local AI changes fast, so re-run before relying on an old row.*

| Date | Computer | Memory | App | Model | Sort 50 emails | Summarise a lease | Read 10 invoices | First reply |
|---|---|---|---|---|---|---|---|---|
| 2026-12-03 | Apple M1 Max | 64 GB | LM Studio (MLX) | google/gemma-4-26b-a4b | fine: 29 s, score 100% | fine: 17 s, score 100% | fine: 19 s, score 100% | 0.7 s |
| 2026-12-06 | Apple M1 Max | 64 GB | LM Studio (MLX) | qwen3.5-9b-mlx | works, slow: 9.6 min, score 90% | not accurate enough: 57 s, score 0% | not accurate enough: 4.1 min, score 30% | 2.2 s |

**How to read it:** *fine* means accurate and quick enough to use every day; *works, slow* means accurate but you'll wait; *not accurate enough* means it failed the answer check. "First reply" is the wait for the very first answer (loading the model), which happens once per session.

Pass marks: emails 80% correct; lease summary keeps at least 4 of 5 key facts (rent, due date, late fee, end date, notice period); invoices 9 of 10 exactly right (vendor, date, total).
