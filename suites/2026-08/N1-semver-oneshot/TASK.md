# N1: D1 (semver) as a one-shot run

Task text and grader: identical to `../D1-semver/TASK.md` and `../D1-semver/grade.py`
(`python3 grade.py <submission.py>` works from this folder too).

What differs is the run condition. The solver agent was given this prompt
(path placeholders instead of the original absolute paths; see `../PROMPTS.md`):

```
BD=<work dir>

**Strict constraint (most important)**: this is a one-shot test.
- You must not run Python. Writing tests and running them is also forbidden.
- Bash may only be used for the timestamp records in 1) and 3) below.
- The only allowed tools are Read (to read the task) and Write (to write the deliverable).
- Submit the code you wrote without verifying it.

1) `date +%s.%N > $BD/t_N1_<model>.start`
2) Read $BD/tasks/D1.md and implement it. OUTPUT_PATH = $BD/out/N1_<model>.py
3) `date +%s.%N > $BD/t_N1_<model>.end`

Final report: one line.
```

(The original prompt was written in Japanese; this is a translation. The Japanese text is in `../PROMPTS.md`.)
