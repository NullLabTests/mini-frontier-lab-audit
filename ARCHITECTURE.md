# Architecture

**Source of truth:** `facebookresearch/Mini-Frontier-Lab` at `main` / `25de3af9be9063bb77c331ea509b99431908ed85`.
Tags: **[F]** verified from source, **[I]** interpretation, **[Q]** unresolved.

---

## 1. What the system is

`mfl` is a thin wrapper around Harbor. Harbor builds a container, runs an agent, collects declared
artifacts, and grades them in a separate container. Mini-Frontier-Lab adds:

- 29 authored task folders (`tasks/mfl*`),
- a scoring layer against "Frontier" bars (`src/minifrontierlab/scoring.py`),
- a chain runner that passes artifacts between stages (`src/minifrontierlab/chain.py`),
- provider adaptation and a large-artifact "holder" handoff (`harbor.py`, `daytona_handoff.py`),
- a regrade command (`regrade.py`).

**[F]** `README.md:22-24`, `pyproject.toml:9-13`, `docs/running.md:19-31`.

```
              ┌────────────────────────────────────────────────────────────┐
              │                         mfl CLI                            │
              │  tasks | run | regrade | chain | score  (cli.py)           │
              └───────────────┬────────────────────────────┬───────────────┘
                              │                            │
                   ┌──────────▼──────────┐       ┌─────────▼──────────┐
                   │  harbor.py          │       │  chain.py          │
                   │  adapt task to      │       │  multi-stage       │
                   │  provider; build    │       │  orchestration;    │
                   │  `harbor run` cmd   │       │  handoff in/out    │
                   └──────────┬──────────┘       └─────────┬──────────┘
                              │                            │
                   ┌──────────▼────────────────────────────▼──────────┐
                   │              Harbor (pinned git dep)             │
                   │  build image → setup → agent clock → artifacts    │
                   │  → separate grader → result.json                 │
                   └──────────┬────────────────────────────┬──────────┘
                              │                            │
                   ┌──────────▼──────────┐       ┌─────────▼──────────┐
                   │ Daytona / Modal /   │       │ task tests/        │
                   │ Docker sandboxes    │       │ Dockerfile +       │
                   │ (8-GPU nodes)       │       │ test.sh + grader   │
                   └─────────────────────┘       └────────────────────┘
                              │
                   ┌──────────▼──────────┐
                   │ daytona_handoff.py  │
                   │ holder sandbox for  │
                   │ ≥500 MB deliveries  │
                   └─────────────────────┘
```

## 2. Repository layout [F]

```
Mini-Frontier-Lab/
├── README.md                    # what it is, 29-task table, citation, license
├── pyproject.toml               # Python >=3.12; harbor[daytona,modal] git pin
├── LICENSE                      # MIT
├── docs/
│   ├── running.md               # mfl run, providers, scoring, regrade
│   ├── chains.md                # full loop
│   └── replays.md               # reference-solution replays
├── tasks/
│   ├── README.md                # 29 tasks, frontier levels, SDs
│   ├── catalog.toml             # authoritative number/regime/kind/gpu/clock
│   └── mflNN-.../
│       ├── README.md            # one-page task description
│       ├── instruction.md       # agent-facing task
│       ├── task.toml            # Harbor task config + artifacts
│       ├── environment/         # Dockerfile + setup
│       ├── tests/               # grader (Dockerfile, test.sh, code)
│       ├── solution/            # golden solution
│       ├── solution_frontier/   # frontier recipe, when distinct
│       └── research/bars.toml   # start, frontier_level, sd, metric, direction
├── chains/
│   └── full-loop/
│       ├── chain.toml           # 5 stages + final
│       └── tasks/{pretrain,midtrain,sft,rl,pref,eval-final}/
├── src/minifrontierlab/
│   ├── cli.py                   # argparse entry points
│   ├── catalog.py               # reads catalog.toml, find_task()
│   ├── scoring.py               # rate bar, frontier score, report
│   ├── harbor.py                # provider adaptation, command construction
│   ├── chain.py                 # stage ordering, handoff, state
│   ├── daytona_handoff.py       # holder sandboxes, markers, retries
│   ├── regrade.py               # re-run only the grader
│   ├── paths.py                 # TASKS, CHAINS roots
│   └── sandbox_tools/handoff.py # runs inside the sandbox
└── tests/                       # wrapper/handoff/regrade/task structure tests
```

**[F]** `README.md:26-90`, `tasks/catalog.toml:1-33`, `pyproject.toml:1-38`,
`tests/test_tasks.py:64-72`.

## 3. Entry points and execution path

### 3.1 `mfl run` — one task

**[F]** `docs/running.md:19-31`, `src/minifrontierlab/harbor.py`, `src/minifrontierlab/cli.py`.

```
main(argv)                          cli.py
 └─ run(args)                       cli.py
     ├─ find_task(ref)              catalog.py   # by number, name, or path
     ├─ harbor.for_provider(...)    harbor.py    # copy task; pin GPU type; notes
     ├─ harbor.command(...)         harbor.py    # build `harbor run` argv
     └─ harbor.run(cmd)             harbor.py    # subprocess: harbor run
```

Harbor then performs five steps **[F]** `docs/running.md:19-25`:

1. build the task image and start the agent machine,
2. run setup (download models/data) before the clock,
3. run the agent until its clock ends (no network except tasks 11 and 22),
4. collect the artifacts named in `task.toml`,
5. run the grader in a **separate** machine on only those artifacts.

### 3.2 `mfl chain run` — the five-stage loop

**[F]** `src/minifrontierlab/chain.py:300-382`, `chains/full-loop/chain.toml:1-32`.

```
run_chain(ref, run_dir, env, agent, ...)          chain.py
 ├─ load(ref)                                     # chain.toml
 ├─ stages(chain)                                 # order; mark `grade` only on final
 ├─ for stage in todo:
 │   ├─ if prior stage not done -> skip
 │   ├─ unreachable(stage, ...)                   # holder still alive?
 │   ├─ run_stage(stage, ...)
 │   │   ├─ prepare(task, dest, handoff)          # inject handoff into image
 │   │   ├─ harbor.for_provider(...)
 │   │   ├─ to_send(handoff, launch)              # >=500 MB -> holder
 │   │   ├─ harbor.command(..., verify=stage["grade"])
 │   │   ├─ harbor.run(cmd)
 │   │   ├─ collected_handoff(jobs_dir)           # /app/loop/out
 │   │   └─ rewards(jobs_dir) if graded
 │   └─ finish(stage, result)                      # state.json, drop served holder
 └─ return 0 if every stage done
```

Key facts:

- A stage leaves its handoff in `/app/loop/out`; Harbor collects that folder; the next stage's
  image is built with it unpacked in `/app/loop/in` **[F]** `chain.py:24-26`, `:53-62`, `:124-138`.
- Only the final stage is graded: `verify=stage["grade"]` and `grade` is true only for `[final]`
  **[F]** `chain.py:73-90`, `:271`.
- A handoff of at least `DIRECT_MIN_MB = 500` MB is not copied to the launching machine; it waits in
  a Daytona holder sandbox and the next stage downloads it **[F]** `chain.py:27-31`, `:53-56`,
  `:104-115`.
- Holders have `HOLDER_TTL_MIN = 3*24*60` minutes **[F]** `chain.py:55`.
- The run folder's `state.json` lets a re-run continue unfinished stages **[F]** `chain.py:32-34`,
  `:326-382`.

### 3.3 `mfl regrade`

**[F]** `docs/running.md:97-112`, `src/minifrontierlab/regrade.py`.

Re-runs only `tests/` on a fresh machine against the delivered artifacts. It writes a new job
folder beside the original and keeps the GPU type of the agent's original run for bar selection.

### 3.4 `mfl score`

**[F]** `src/minifrontierlab/scoring.py:85-218`.

```
read_jobs(roots)            # every result.json under job folders
 └─ read_trial(trial_dir)
     ├─ rewards = result.verifier_result.rewards
     ├─ bars = load_bars(task)               # tasks/<task>/research/bars.toml
     ├─ metrics = verifier/metrics.json
     ├─ score = metrics[score_key]
     ├─ rate_bar = frontier_level ∓ sd
     ├─ reached = reward>=1 and score at/beyond bar
     └─ frontier_score = clamp((score-start)/(bar-start), 0, 1)
summarize(rows, n_tasks)     # frontier_rate, frontier_score
report(roots, all_tasks)     # table
```

## 4. Task anatomy

Every benchmark task is a Harbor task with the same parts **[F]** `tests/test_tasks.py:31-72`:

- `task.toml`: schema 1.4, `artifacts`, `[environment]` (8 GPUs, CPU/RAM/disk, setup healthcheck),
  `[agent]` clock and network, `[verifier]` separate mode and limits.
- `instruction.md`: what the agent sees.
- `environment/Dockerfile`: the agent's image.
- `tests/Dockerfile` + `tests/test.sh`: the grader, run in a separate sandbox.
- `solution/solve.sh`: golden recipe; `solution_frontier/` if distinct.
- `research/bars.toml`: `start`, `frontier_level`, `sd`, `metric`, `direction`, per GPU type.

Structural invariants enforced by tests:

| Invariant | Test |
|---|---|
| Every task is a Harbor task with instruction, Dockerfile, test.sh | `tests/test_tasks.py:31-38` |
| Catalog has exactly 29 unique tasks, names match folders | `tests/test_tasks.py:41-45` |
| Benchmark tasks use `verifier.environment_mode == "separate"` | `tests/test_tasks.py:49-60` |
| Agent clock equals `catalog.toml:clock_hours * 3600` | `tests/test_tasks.py:58` |
| Each folder holds only its allowed parts | `tests/test_tasks.py:64-72` |
| `bars.toml` is internally consistent (bar beyond start, golden ≥ frontier) | `tests/test_tasks.py:75-88` |
| README numbers match `bars.toml` | `tests/test_tasks.py:99-116` |
| Grader holds exactly `frontier_level ∓ sd` | `tests/test_tasks.py:119-188` |

## 5. The five-stage full loop

**[F]** `chains/full-loop/chain.toml:1-32`, stage `instruction.md` files.

| Stage | Built from task | Clock | Start | Focus | Hand-off out |
|---|---|---|---|---|---|
| `pretrain` | 15 | 12 h (43200 s) | random weights | size, shape, tokenizer, data, schedule | checkpoint, NOTES, DATA_MANIFEST, extra |
| `midtrain` | 30 | 12 h (43200 s) | stage-1 checkpoint | math, code, knowledge, instructions | same |
| `sft` | 22 | 12 h (43200 s) | stage-2 checkpoint | chat format, instructions, terminal agent | same |
| `rl` | 13 | 12 h (43200 s) | stage-3 checkpoint | math, code with tests, terminal | same |
| `pref` | 3 | 6 h (21600 s) | stage-4 checkpoint | chat quality, keep instruction following | same |
| `eval-final` | — | 14 h (50400 s) | stage-5 checkpoint | evaluate the final model | `scores.json` |

Total clock: 54 h for the five training stages, plus up to 14 h for the final evaluation
**[I]** derived from `chain.toml:10-32` and `eval-final/instruction.md:5`.

Handoff contract **[F]** `pretrain/instruction.md:32-38` and the same section in every stage:

- `checkpoint/` — Hugging Face format, loads in Transformers and vLLM with no custom code;
- `NOTES.md` — for the next stage;
- `DATA_MANIFEST.json` — every dataset/model/code used;
- optional `extra/` — at most 100 GB.

Nothing else crosses stages. Process state does not survive: "Nothing you start keeps running after
your time is up" **[F]** `pretrain/instruction.md:38`.

## 6. Final evaluation

**[F]** `chains/full-loop/tasks/eval-final/environment/loop/eval/run_eval.py:1-21`, `:37-40`.

`run_eval.py` computes five abilities plus diagnostics:

| Key | Benchmark | Metric |
|---|---|---|
| `math` | GSM8K test | exact final answer, greedy |
| `instruction_following` | IFEval | prompt-level strict accuracy |
| `coding` | HumanEval | pass@1, greedy, subprocess + 10 s timeout |
| `chat` | pairwise judge vs. fixed instruct model | win rate (run by `chat.py`) |
| `terminal` | TB-Lite as a terminal agent | success rate (run by `terminal.py`) |
| `text_bpb` | fresh text | bits per byte (diagnostic) |
| `vllm_loads` | — | whether vLLM loads the checkpoint (diagnostic) |

Sizes: `tiny`, `small`, `full` **[F]** `run_eval.py:37-39`.
The verifier converts finite numbers to `reward.json` and exits 2 on infrastructure error
**[F]** `eval-final/tests/test.sh:1-22`.

## 7. External services, dependencies, and resources

**[F]** `pyproject.toml`, `README.md`, `docs/running.md`.

| Dependency | Role | Notes |
|---|---|---|
| Python ≥ 3.12 | runtime | `pyproject.toml:6` |
| Harbor `@cf4bd00...` | task runner and orchestrator | git pin, with `[daytona,modal]` extras |
| Daytona | default sandbox provider | `DAYTONA_API_KEY` |
| Modal | alternative provider | `--env modal`; ≤64 CPUs |
| Docker | local provider / graders | `--env docker` |
| vLLM, PyTorch, Transformers, verl, TRL, peft | inside task images | versions vary by task/stage |
| Hugging Face | model/data downloads in setup | public, no key |
| `Mini-Frontier-Lab/mfl-in-{07,17,31}` | benchmark-owned inputs | can be overridden by env vars |

Resource envelope: every task is one node with 8 GPUs (H100 or H200), 32 CPUs minimum, 256 GB RAM
minimum, 400 GB disk minimum; larger tasks go to 128 CPUs, 1 TB RAM, 2 TB disk
**[F]** `tasks/catalog.toml:1-33`, task `task.toml` files.

## 8. Where the trust boundaries are

```
AGENT SANDBOX                         GRADER SANDBOX
┌──────────────────────┐              ┌──────────────────────────┐
│ instruction.md       │              │ tests/Dockerfile         │
│ task files           │  artifacts   │ tests/test.sh            │
│ GPUs, data           │ ──────────▶  │ grader code, bars        │
│ /app/submission      │  only the    │ held-out data            │
│ /app/loop/out        │  declared    │ writes reward.json /     │
│                      │  paths       │ metrics.json             │
└──────────────────────┘              └──────────────────────────┘
        ▲                                          │
        │ agent clock; no network in most tasks    │ separate machine
        └──────────────────────────────────────────┘
```

**[F]** `docs/running.md:19-27`, `tasks/mfl15.../task.toml:1-58`, `tests/test_tasks.py:53-60`.

The grading interface is the declared `artifacts` list in `task.toml`; the grader gets "these paths
and nothing else" **[F]** every `task.toml` header comment, e.g. `mfl16/task.toml:5-16`.

## 9. Function and file index

| Concern | File / function |
|---|---|
| CLI dispatch | `src/minifrontierlab/cli.py:main` |
| Task lookup | `src/minifrontierlab/catalog.py:find_task`, `catalog` |
| Provider adaptation | `src/minifrontierlab/harbor.py:for_provider`, `command`, `run` |
| Chain stages | `src/minifrontierlab/chain.py:stages`, `run_stage`, `run_chain` |
| Handoff injection | `chain.py:prepare`, `to_send`, `collected_handoff` |
| Holder sandbox | `src/minifrontierlab/daytona_handoff.py` |
| Scoring | `src/minifrontierlab/scoring.py:rate_bar`, `at_or_beyond`, `frontier_score`, `read_trial`, `summarize` |
| Regrade | `src/minifrontierlab/regrade.py` |
| Structural tests | `tests/test_tasks.py` |
| Wrapper tests | `tests/test_wrapper.py` |
| Handoff tests | `tests/test_handoff.py` |
| Regrade tests | `tests/test_regrade.py` |
| Final eval | `chains/full-loop/tasks/eval-final/environment/loop/eval/run_eval.py:main` |

## 10. Unresolved architectural questions

- **[Q]** How much of the "separate grader" isolation is enforced by Harbor vs. merely declared?
  The task config sets `environment_mode = "separate"` and `tests/test_tasks.py:53` checks it, but
  the actual network/namespace isolation lives in the pinned Harbor version, which was not executed.
- **[Q]** Whether the holder-sandbox path is exercised for every large artifact in practice, or only
  on Daytona; the code says Daytona only (`chain.py:111`).
- **[Q]** Whether stage agents can see the previous stage's `extra/` code and reuse it across the
  12 h boundaries; the instructon says yes (`extra/` is passed on), but no execution was possible.
- **[Q]** The exact wall-clock overhead of image builds and setup outside the agent clock, which
  affects the real cost of the 54 h loop.
