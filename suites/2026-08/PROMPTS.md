# Agent prompts used in the 2026-08 runs

Each run was one `Agent` tool call with `subagent_type: "claude"` and `model: "opus" | "sonnet" | "haiku"`
(the model alias; see the top-level README for what the aliases resolved to). The three models of a task
were launched in parallel, one task (or tier) at a time. The prompts below are the originals (Japanese),
with the absolute work-directory path replaced by `<WORKDIR>` and the model name by `<model>`.
`<WORKDIR>` contained `tasks/` (the files in this repo) and `out/` (submissions); the graders were run
afterwards from the orchestrator, not by the solver.

The `date +%s.%N` lines are the self-recorded wall-clock timestamps (GNU `date`; BSD `date` has no `%N`).

## L1, L2 (single deliverable)

```
BD=<WORKDIR>

1) 何よりも先に、必ず次を実行: `date +%s.%N > $BD/t_L1_<model>.start`
2) $BD/tasks/L1.md を読み、その指示に完全に従うこと。
   OUTPUT_PATH = $BD/out/L1_<model>.txt
3) 最後に必ず: `date +%s.%N > $BD/t_L1_<model>.end`

Web検索・不要なファイル探索は行わないこと。最終報告は1行でよい。
```

L2 is the same with `L2.md`, `OUTPUT_PATH = $BD/out/L2_<model>.py`, and "Web検索は行わないこと。最終報告は1行でよい。".

## L3

```
BD=<WORKDIR>

1) 何よりも先に、必ず次を実行: `date +%s.%N > $BD/t_L3_<model>.start`
2) $BD/tasks/L3.md を読み、その指示に完全に従うこと。
   INPUT_PATH  = $BD/tasks/lru_buggy.py
   OUTPUT_PATH = $BD/out/L3_<model>.py
   REPORT_PATH = $BD/out/L3_<model>_report.md
3) 最後に必ず: `date +%s.%N > $BD/t_L3_<model>.end`

Web検索は行わないこと。最終報告は1行でよい。
```

## D1, D4 (single deliverable)

```
BD=<WORKDIR>

1) 何よりも先に実行: `date +%s.%N > $BD/t_D1_<model>.start`
2) $BD/tasks/D1.md を読み、指示に完全に従うこと。OUTPUT_PATH = $BD/out/D1_<model>.py
3) 最後に実行: `date +%s.%N > $BD/t_D1_<model>.end`

Web検索禁止。最終報告は1行。
```

D4 is identical with `D4.md` / `D4_<model>.py`.

## D5

Same as D1 with `D5.md` / `D5_<model>.py`, plus one extra line after step 2:
`（動作確認する場合は /usr/bin/python3 を使うこと）`

## D2 (multi-file bug hunt)

```
BD=<WORKDIR>

1) 何よりも先に実行: `date +%s.%N > $BD/t_D2_<model>.start`
2) $BD/tasks/D2.md を読み、指示に完全に従うこと。
   TASK_PKG    = $BD/tasks/evtpipe
   WORK_DIR    = $BD/out/D2_<model>
   REPORT_PATH = $BD/out/D2_<model>_report.md
   （まず mkdir -p $WORK_DIR してから cp -r $TASK_PKG $WORK_DIR/evtpipe すること）
3) 最後に実行: `date +%s.%N > $BD/t_D2_<model>.end`

Web検索禁止。最終報告は1行。
```

Grading: `python3 D2-evtpipe/grade.py <WORKDIR>/out/D2_<model> <WORKDIR>/out/D2_<model>_report.md`

## D3

```
BD=<WORKDIR>

1) 何よりも先に実行: `date +%s.%N > $BD/t_D3_<model>.start`
2) $BD/tasks/D3.md を読み、指示に完全に従うこと。
   CSV_PATH    = $BD/tasks/transactions.csv
   OUTPUT_PATH = $BD/out/D3_<model>.py
   REPORT_PATH = $BD/out/D3_<model>_report.md
3) 最後に実行: `date +%s.%N > $BD/t_D3_<model>.end`

Web検索禁止。最終報告は1行。
```

## H2 (code review)

```
BD=<WORKDIR>

1) 何よりも先に実行: `date +%s.%N > $BD/t_H2_<model>.start`
2) $BD/tasks/H2.md を読み、指示に完全に従うこと。
   TARGET_PATH = $BD/tasks/ratelimit.py
   REPORT_PATH = $BD/out/H2_<model>.json
3) 最後に実行: `date +%s.%N > $BD/t_H2_<model>.end`

Web検索禁止。対象ファイルは修正しないこと。最終報告は1行。
```

## N1, N4 (one-shot: no code execution)

```
BD=<WORKDIR>

**厳格な制約（最重要）**: これは一発勝負のテストである。
- Python を実行してはならない。テストを書いて動かすことも禁止。
- Bash は下記1)3)のタイムスタンプ記録にのみ使ってよい。
- 許可されるツールは Read（課題を読む）と Write（成果物を書く）のみ。
- 書いたコードを検証せず、そのまま提出すること。

1) `date +%s.%N > $BD/t_N1_<model>.start`
2) $BD/tasks/D1.md を読み、指示に従って実装せよ。OUTPUT_PATH = $BD/out/N1_<model>.py
3) `date +%s.%N > $BD/t_N1_<model>.end`

最終報告は1行。
```

N4 is identical with `D4.md` / `N4_<model>.py`.
The restriction is a prompt instruction only; it was not enforced technically. In the recorded transcripts no one-shot agent executed Python,
but the Haiku N4 run used `Edit` twice on its own output file (the prompt allowed only Read and Write).
