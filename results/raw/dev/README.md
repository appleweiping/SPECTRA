# Development runs (not test evidence)

- `DEV24_LHS`, `DEV24_TPE`: SPECTRA v2 variant selection on the 24-task development subset
  (`data/bench/dev24_sizing_tasks.jsonl`, disjoint from every test suite). The TPE global stage was
  selected (closure 16/20 vs 15/21 at the time of selection; robust 3 vs 2 tasks).
- `PILOT_V2`, `PILOT_V3`, `PILOT_E1`: early pilots on six/three tasks of the historical 36-task and
  61-task suites, run before the round-0 review fixes (old baseline protocol). They informed the
  method changes and are therefore not test evidence; the held-out suite replaces those tasks.
