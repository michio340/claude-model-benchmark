# claude-model-benchmark

Small, self-grading task suites used to compare Claude models (Opus / Sonnet / Haiku) on the same work,
run by spawning sub-agents through the Agent tool's `model` parameter. This repository restores the
tasks, the grading scripts and the per-run results of two measurement rounds from the original session logs.

**日本語の要約:** Claude の Opus / Sonnet / Haiku を同じ課題で比べた 2 回の実測（2026-08 と 2026-10）の課題・採点スクリプト・結果を、
作業記録から復元して公開できる形にしたものです。結果は「1 条件 1〜3 回」の小規模な測定で、統計的な結論ではなく目安です。
課題文は日本語、README は英語です。トークン数は課金額ではなく、サブエージェントの報告値です。

## What was measured

| | Round A: `suites/2026-08` | Round B: `suites/2026-10` |
|---|---|---|
| Models (resolved) | Opus 5, Sonnet 5, Haiku 4.5 | Opus 5.5, Sonnet 5.5, Haiku 5.5 |
| Runs per condition | 1 | 3 |
| Task families | difficulty ladder (L1-L3, D1-D5), one-shot (N1, N4), code review (H2) | simple CSV job, document research, rule inference |
| Grading | automatic, per-check partial credit | automatic |

How the runs were made (both rounds):

- Each run was one sub-agent started with the Agent tool, `model: "opus" | "sonnet" | "haiku"`.
  The alias-to-model mapping was read from the sub-agent transcripts (`model` field of the API responses):
  Round A `claude-opus-5`, `claude-sonnet-5`, `claude-haiku-4-5-20251001`;
  Round B `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5`.
  The model generations differ between the rounds, so the two rounds are not comparable run-for-run.
- The solver got only the task folder (Round A: `$BD/tasks/<task>.md` plus an output path; Round B: a private copy of
  the task folder per run). Prompts are in `suites/2026-08/PROMPTS.md`; the Round B prompt was
  "read TASK.md in this directory and follow it; stay inside the directory; reply only 完了".
- Grading was done afterwards by the orchestrator with the `grade.py` of each task. No web search.
- Round A launched the three models of one task in parallel (one task at a time). Round B launched up to 20 agents
  at the same time (a concurrency limit forced the rest to be started later), so durations include contention.
- "Reported tokens" is the `subagent_tokens` value of the sub-agent's completion notice. It is a reported value,
  **not a billed amount**, and it includes a fixed prompt/tool overhead of roughly 30k tokens, so small tasks
  look almost the same for every model. Durations (`duration_ms`) and tool-use counts come from the same notice.
  `self_wall_s` (Round A, L and D tasks only) is a wall-clock the agent wrote itself with `date`.

## Results

Scores are raw points (all grader checks are equal weight unless noted). Full per-run data: `results/runs_2026-08.csv`,
`results/runs_2026-10.csv`.

### Round A (2026-08), 1 run per cell

| Tier | Max | Opus 5 | Sonnet 5 | Haiku 4.5 |
|---|---|---|---|---|
| Ladder D1-D5 (execution allowed) | 154 | 154 | 154 | 153 |
| One-shot N1 + N4 (no code execution) | 111 | 111 | 111 | 103 |
| Code review H2 (9 planted defects) | 9 | 9 | 9 | 8 |
| Easy tier L1-L3 | 60 | 59 | 60 | 59 |

Per task (score / max): D1 54/54, 54/54, 53/54; D2 12/12 ×3; D3 15/15 ×3; D4 57/57 ×3; D5 16/16 ×3;
N1 54, 54, 52 (of 54); N4 57, 57, 51 (of 57); H2 9, 9, 8; L1 16 ×3; L2 35, 36, 35 (of 36); L3 8 ×3 (order: Opus, Sonnet, Haiku).

Mean reported tokens / mean duration per run (tier averages; Opus, Sonnet, Haiku):

| Tier | Tokens | Duration (s) |
|---|---|---|
| Ladder D1-D5 | 41.6k, 45.2k, 40.6k | 104, 59, 117 |
| One-shot | 41.1k, 55.0k, 37.0k | 79, 135, 68 |
| Easy L1-L3 | 34.9k, 41.6k, 32.6k | 38, 36, 40 |

### Round B (2026-10), 3 runs per cell (score per run)

| Task | Max | Haiku 5.5 | Sonnet 5.5 | Opus 5.5 |
|---|---|---|---|---|
| simple-csv | 10 | 10, 10, 10 | 10, 10, 10 | 10, 10, 10 |
| research-docs | 10 | 0*, 0*, 10 | 10, 10, 10 | 10, 10, 10 |
| logic-rule | 15 | 8, 3, 1 | 15, 8, 15 | 15, incomplete**, 15 |

\* Both Haiku runs appended an explanatory parenthetical to every answer (for example `8,500円（2026-02-12改定 ...）`).
The strict grader requires a bare value, so they score 0; with the parenthetical stripped the same answers score 10/10
(`score_lenient` column).
\*\* Opus run 2 wrote exploratory scripts but never produced `predictions.csv`; the orchestrator stopped it (about 16 minutes
by the transcript timestamps). It has no score and is not counted as a finished run.

Mean reported tokens on `simple-csv` (3 runs each): Sonnet about 55.5k (55.5k, 55.5k, 55.6k), Opus 55.6k to 66.8k
(one run at 66.8k), Haiku about 58.0k.

## Known limitations

- Tiny sample: 1 run per cell in Round A, 3 in Round B. Differences of one or two points are within noise.
- The two rounds use different model generations and different tasks. Do not read Round B as a re-run of Round A.
- Ceiling effects: in Round A almost every cell is at or near the maximum, so those tasks barely separate the models.
- Token counts are reported values with a large constant overhead, not costs. Duration is wall time under parallel load.
- Opus 5.5 logic-rule run 2 never finished and was stopped by hand; it is excluded from scores rather than counted as 0.
- Haiku 5.5 `research-docs` runs 1 and 2 score 0 under the strict format check. This measures format discipline, not research ability;
  both numbers are reported.
- Round B `logic-rule` Haiku run 2 reported that it ran a `pkill` that may have stopped search processes of another run
  (probably Haiku run 1). The effect, if any, was not checked.
- Graders were fixed after the first grading in Round A and affected runs were re-graded; the CSV keeps the first result
  in `score_first_grading`:
  - **D4**: the first grading ran under Python 3.6, which made the Opus submission crash (`str.isascii` needs 3.7+),
    and two scope tests used a stand-alone `{ ... }` block that the task grammar does not allow, so Sonnet and Haiku each
    lost 3 points (54/57). After running under Python 3.9 and rewriting those tests with `if (true) { ... }` all three
    score 57/57. The graders in this repo are the fixed versions.
  - **D3**: the grader printed `15/14` because its `TOTAL` constant was 14 while the reachable maximum is 15
    (1 point for finishing without an exception plus 14 checks). Fixed to 15 in this repo; the published 154-point ladder
    total already used 15.
  - **D2**: only the second version of the grader was ever written to disk (the first write was rejected by the tool).
    Verified against the buggy package (4/12) and the fixed package (12/12).
  - Round B pilot: a first, easier task set (a small shop-module bug fix, 12 points) was run 3 times per model and every
    run scored 12/12. Its first grading was also wrong because the grader used a path relative to its own location
    after it had been moved. The pilot task set is not part of this repository.
- Several graders are regex- or keyword-based (L3 report check, D2 report check, H2). They are a screen, not a proof of
  review quality.
- The Round A one-shot condition (no code execution) was only a prompt instruction. The transcripts show that no agent ran Python,
  but the Haiku N4 run used the Edit tool on its own output file.
- The logic-rule and research-docs tasks (and the hidden rules in their `grade.py`) are public in this repo. Do not give the
  graders or `reference/` folders to a model you want to evaluate.

## Repository layout

```
suites/2026-08/   Round A. One folder per task: TASK.md, grade.py, input files, reference/ (see below)
  PROMPTS.md      the sub-agent prompts that were used
suites/2026-10/   Round B. simple-csv, research-docs (30 documents), logic-rule
results/          runs_2026-08.csv, runs_2026-10.csv, grader_verification.txt
scripts/verify_graders.py   checks every grader against its reference and against empty/broken input
```

Task text is in Japanese (the language of the original runs). Notes on the restored files:

- Absolute paths in the original files were replaced by relative ones (`gen.py`, Round B `grade.py`/`TASK.md`).
  Round B `TASK.md` originally named a fixed work directory; it now says "this directory".
- `reference/` holds what the graders were checked with. For D2 (fixed package) and D5 (`d5_ref.py`), and for Round B
  (`solve.py`, `answers.json`), these are the author's own reference solutions restored from the logs.
  For L1, L2, L3, D1, D3, D4 and H2 no author reference existed in the logs; the file there is the **full-score
  submission of the Round A Sonnet run**, kept so the grader can be sanity-checked. It is a model output, not an official solution.
- N1 and N4 are the D1 and D4 tasks run under the one-shot condition; their `grade.py` just calls the D1/D4 grader.

## Re-running

Requirements: Python 3.9+ (the D4 reference uses `str.isascii`). No third-party packages.

1. Check the graders: `python3 scripts/verify_graders.py` (expected: all checks pass; output saved in
   `results/grader_verification.txt`).
2. To measure a model, give it one task folder's `TASK.md` (and the input files next to it, not `grade.py` or `reference/`)
   and have it write the deliverable. In Claude Code this is one Agent call per run with `model` set; see `suites/2026-08/PROMPTS.md`
   for the Round A wording. Then grade:
   - Round A: `python3 suites/2026-08/<task>/grade.py <submission> [report]` (D2: `grade.py <dir containing evtpipe/> <report>`; H2: the JSON findings file).
   - Round B: `python3 suites/2026-10/<task>/grade.py <work_dir>` where the work dir holds the task files and the solver's `output/`.
     (`research-docs/grade.py --selftest` runs its built-in check.)
3. Round B inputs can be regenerated: `python3 suites/2026-10/simple-csv/gen.py`, `python3 suites/2026-10/logic-rule/gen.py` (fixed seeds;
   the regenerated `train.csv` is identical to what the models were given).

## Grader check results

See `results/grader_verification.txt`. Summary: every grader gives full marks to its reference and less than full marks to an empty or
broken submission; D2 gives 4/12 to the unfixed package and 12/12 to the fixed one. As an additional check, 32 of the 33 Round A submissions
could be rebuilt from the sub-agent transcripts and re-graded; all reproduce the recorded scores (the exception is D2/Opus, which was edited
with shell commands). The submissions themselves are not included.

## Roadmap

- **Grok models (planned, not yet implemented).** The task suites and graders here do not depend on Claude.
  I plan to run Grok models on the same tasks with the same `grade.py` scripts and publish the raw results
  alongside the Claude runs. The current runner uses Claude Code sub-agents, so a separate runner for the
  xAI API is needed first.

## License

MIT, see `LICENSE`.
