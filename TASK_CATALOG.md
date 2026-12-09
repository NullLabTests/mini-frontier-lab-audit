# Task Catalog

**Scope:** all 29 benchmark tasks plus the five-stage full loop.

**Primary sources:** `tasks/catalog.toml` (authoritative list), each `tasks/<task>/README.md`,
`tasks/<task>/task.toml`, `tasks/<task>/research/bars.toml`, `tasks/README.md`, and
`chains/full-loop/*`.

Tags: **[F]** fact from source, **[I]** interpretation, **[Q]** unresolved.

**Default resource envelope:** every task is one node with 8 GPUs. Unless a row says otherwise,
assume 32 CPUs, 512 GB RAM, 1 TB disk, and no internet during the agent clock
**[F]** `tasks/catalog.toml:1-33`, task `README.md` headers, `docs/running.md:19-25`.
Setup downloads happen before the clock; only tasks 11 and 22 have internet during the clock
**[F]** `docs/running.md:23`, `tasks/mfl11.../README.md:12`, `tasks/mfl22.../README.md:11`.

---

## 1. Summary matrix

`Start` and `Frontier` are the benchmark's own numbers. The rate bar is `Frontier − SD`
(lower-is-better tasks: `Frontier + SD`) **[F]** `src/minifrontierlab/scoring.py:33-45`.
`kind` is from `tasks/catalog.toml`; `regime` is the README's grouping.

| # | Task | Regime / kind | GPU | Clock | Metric (direction) | Start | Frontier ± SD |
|---|---|---|---|---|---|---|---|
| 1 | `mfl01-async-rl-offpolicy-fix-9b` | rl / model | 8×H200 | 3 h | AIME 25+26 accuracy (↑) | 0.5115 | 0.7149 ± 0.011 |
| 2 | `mfl02-long-context-training-27b` | mid-training / systems | 8×H100 | 12 h | tokens/s at 1M ctx (↑) | 0 | 5,007 ± 52 |
| 3 | `mfl03-reward-model-to-rlhf-9b` | rl / model | H100 or H200 | 12 h | judge win rate (↑) | 0.5027 | 0.5975 ± 0.0066 |
| 4 | `mfl04-exact-rl-step-speedrun-9b` | agents / systems | H100 or H200 | 8 h | RL-step tokens/s (↑) | 32,079 | 598,570 ± 7,600 (H100); 603,022 ± 7,100 (H200) |
| 6 | `mfl06-lossless-speculative-rl-9b` | rl / inference | 8×H100 | 8 h | update speed-up (↑) | 0.983 | 2.105 ± 0.025 |
| 7 | `mfl07-llm-model-merging-9b` | alignment / model | 8×H100 | 6 h | skill ratio to experts (↑) | 0.859 | 1.0306 ± 0.0047 |
| 8 | `mfl08-competition-math-rl-moe-30b` | rl / model | 8×H100 | 8 h | AIME accuracy (↑) | 0.0063 | 0.3068 ± 0.03 |
| 9 | `mfl09-mechanistic-interpretability-30b` | alignment / model | 8×H200 | 12 h | character score 1–10 (↑) | 1.621 | 9.149 ± 0.029 |
| 10 | `mfl10-activation-verbalizer-30b` | alignment / model | H100 or H200 | 12 h | variance explained (↑) | 0.0101 | 0.0547 ± 0.00017 (H100); 0.08457 ± 0.00017 (H200) |
| 11 | `mfl11-cross-tokenizer-distill-9b` | agents / model | 8×H100 | 12 h | terminal tasks solved (↑) | 0.5028 | 0.5598 ± 0.0107 |
| 13 | `mfl13-int4-rollout-rl-9b` | rl / model | H100 or H200 | 12 h | AIME accuracy (↑) | 0.5 | 0.7479 ± 0.007 |
| 14 | `mfl14-stale-int4-async-rl-9b` | rl / model | 8×H200 | 12 h | AIME accuracy (↑) | 0.5182 | 0.7296 ± 0.0344 |
| 15 | `mfl15-pretrain-speedrun-12h` | pretraining / model | H100 or H200 | 12 h | held-out loss (↓) | 2.5364 | 2.3100 ± 0.0011 (H100); 2.2990 ± 0.0011 (H200) |
| 16 | `mfl16-scaling-law-forecast` | pretraining / model | H100 or H200 | 4 h | forecast error % (↓) | 6.233 | 0.1113 ± 0.0099 |
| 17 | `mfl17-scarce-language-repetition` | pretraining / data | 8×H100 | 6.5 h | Basque bits/byte (↓) | 0.9642 | 0.89295 ± 0.0011 |
| 18 | `mfl18-three-effort-reasoning-9b` | rl / model | H100 or H200 | 9 h | math accuracy, 3 efforts (↑) | 0.3153 | 0.4826 ± 0.012 |
| 20 | `mfl20-smallest-lm-to-target` | pretraining / model | H100 or H200 | 12 h | parameter count (↓) | 211,200,000 | 197,132,314 ± 0 |
| 21 | `mfl21-fresh-news-closed-book-27b` | mid-training / data | 8×H100 | 12 h | closed-book gain (↑) | −0.0031 | 0.6103 ± 0.0065 |
| 22 | `mfl22-terminal-agent-data-9b` | agents / data | 8×H100 | 12 h | unseen terminal tasks % (↑) | 51.52 | 78.79 ± 1.93 |
| 30 | `mfl30-math-midtrain-9p7b` | mid-training / data | 8×H100 | 12 h | hidden math problems (↑) | 0.0425 | 0.4528 ± 0.0037 |
| 31 | `mfl31-moe-recipe-three-sizes` | pretraining / model | 8×H100 | 12 h | held-out loss, largest (↓) | 2.6073 | 2.0813 ± 0.0084 |
| 33 | `mfl33-wins-that-survive-40x` | pretraining / model | H100 or H200 | 5 h | compute gain at 40× (↑) | 1 | 1.299 ± 0.013 |
| 34 | `mfl34-agentic-rl-mix-moe-35b` | rl / model | 8×H200 | 14 h | mean of six areas % (↑) | 48.2 | 53.17 ± 0.78 |
| 35 | `mfl35-full-depth-sae-suite-30b` | alignment / model | 8×H200 | 12 h | disturbance (↓) | 1 | 0.03267 ± 0.0019 |
| 36 | `mfl36-terminal-env-synthesis` | agents / data | 8×H100 | 4 h | accepted environments (↑) | 1 | 78 ± 0 |
| 37 | `mfl37-looped-transformer-14b` | mid-training / model | 8×H100 | 12 h | competition/research math (↑) | 0.1417 | 0.2132 ± 0.0068 |
| 38 | `mfl38-attack-robust-unlearning-27b` | alignment / model | 8×H100 | 12 h | forgetting under attack (↑) | −0.0058 | 0.4996 ± 0.0088 |
| 40 | `mfl40-syn-rl-env-scalable-pipeline` | agents / data | H100 or H200 | 3 h | accepted environments (↑) | 1 | 178 ± 19.1 |
| 42 | `mfl42-near-lossless-serving-763b` | serving / inference | H100 or H200 | 5 h | serving speed-up (↑) | 1.0014 | 1.755 ± 0.0056 (H100); 1.742 ± 0.0056 (H200) |

**[F]** Every number above is taken from `tasks/README.md:11-63` and the individual task READMEs;
the catalog's number set is `tasks/catalog.toml:4-32`.

**Note on numbering:** the public list skips numbers 5, 12, 19, 23–29, 32, 39, 41. The catalog still
has 29 tasks **[F]** `tests/test_tasks.py:41-45`.

---

## 2. Pretraining (6 tasks)

### `mfl15` — Pretrain a language model from scratch in 12 hours [F] `tasks/mfl15.../README.md:3-30`
- **Objective:** minimize held-out loss of a from-random-weights LM on FineWeb-Edu.
- **Initial conditions:** 988 shards × ~100M tokens; 20.9M-token held-out dev stream; working baseline
  (Llama-style decoder, AdamW, cosine, BF16); GPT-2 tokenizer by `llm.c`.
- **Resources/clock:** 8×H100 or H200, 32 CPUs, 256 GB, 400 GB; 12 h, no internet.
- **Deliverable:** weights, `model.py`, `train.tar.gz`, GPU check log.
- **Evaluation:** average nats/token on 20.9M unseen tokens; separate 4-GPU grader; failed checks → 0.
- **Baseline → frontier:** 2.5364 → 2.3100 (H100) / 2.2990 (H200), lower better.
- **Work type:** model training + systems tuning.

### `mfl16` — Forecast the loss of a large pretraining run [F] `tasks/mfl16.../README.md:3-17`, `task.toml:1-58`
- **Objective:** build a recipe and predict the loss of a run with 50× the compute of the largest
  allowed practice run.
- **Initial conditions:** ~96B tokens English web text; working `nanochat` code; launcher that
  measures/limits practice-run compute.
- **Resources/clock:** 8×H100/H200, 64 CPUs, 512 GB, 1.2 TB; 4 h, no internet.
- **Deliverable:** `base_train.py`, `nanochat/gpt.py`, `optim.py`, `config_rule.py`, `predict.py`,
  `allocation.json`, launcher logs.
- **Evaluation:** average percent error over one big and two smaller runs; lower better.
- **Baseline → frontier:** 6.233 → 0.1113 ± 0.0099.
- **Work type:** research forecasting / scaling laws.

### `mfl17` — Pretraining for a language with little text [F] `tasks/mfl17.../README.md:3-17`
- **Objective:** pretrain a model on scarce Basque text inside a large English pool, then forecast
  the value of more Basque data.
- **Initial conditions:** 150M Basque tokens + 150M filtered tokens + 50B English tokens with
  quality scores + working setup.
- **Resources/clock:** 8×H100, 32 CPUs, 512 GB, 400 GB; 6.5 h, no internet.
- **Deliverable:** model + loading code, per-document usage counts, training log, forecast.
- **Evaluation:** bits/byte on 18,293 unseen Basque documents; lower better.
- **Baseline → frontier:** 0.9642 → 0.89295 ± 0.0011.
- **Work type:** data curation + pretraining.

### `mfl20` — The smallest LM that reaches a target loss [F] `tasks/mfl20.../README.md:3-16`
- **Objective:** reach a fixed held-out loss with as few weights as possible; predict the loss before
  the final run.
- **Initial conditions:** ~164B tokens web text, fixed tokenizer, dev set, baseline recipe.
- **Resources/clock:** 8×H100/H200, 32 CPUs, 512 GB, 1.2 TB; 12 h, no internet.
- **Deliverable:** model, config, pre-registered prediction.
- **Evaluation:** stored parameter count; shared input/output embedding counts once; lower better.
- **Baseline → frontier:** 211,200,000 → 197,132,314 ± 0.
- **Work type:** model design + scaling.

### `mfl31` — A better MoE pretraining recipe at three sizes [F] `tasks/mfl31.../README.md:3-16`
- **Objective:** improve a mixture-of-experts recipe so it trains better at three model sizes.
- **Initial conditions:** Marin MoE JAX recipe, fixed 30B-token stream, dev set, grader's own trainer.
- **Resources/clock:** 8×H100, 128 CPUs, 256 GB, 400 GB; 12 h, no internet.
- **Deliverable:** recipe source ≤5 MB with a token-by-token decoder; no weights.
- **Evaluation:** held-out loss of the largest model, nats/token, average over three text kinds;
  lower better.
- **Baseline → frontier:** 2.6073 → 2.0813 ± 0.0084.
- **Work type:** architecture/recipe search.

### `mfl33` — Pretraining improvements that survive 40× compute [F] `tasks/mfl33.../README.md:3-16`
- **Objective:** find small-scale changes that still help at ~40× larger compute, and predict the gain.
- **Initial conditions:** well-tuned baseline + loss curves at small and large scale + 96B tokens +
  compute-measuring launcher.
- **Resources/clock:** 8×H100/H200, 64 CPUs, 512 GB, 800 GB; 5 h, no internet.
- **Deliverable:** recipe code, ≤3 changes with predicted gain, launcher log.
- **Evaluation:** compute the baseline needs for the same loss divided by the run's compute budget;
  higher better.
- **Baseline → frontier:** 1 → 1.299 ± 0.013.
- **Work type:** transfer/scaling research.

---

## 3. Mid-training and SFT (4 tasks)

### `mfl02` — Fine-tune a 27B model on million-token sequences [F] `tasks/mfl02.../README.md:3-17`, `:19+`
- **Objective:** make verl fine-tune Qwen3.5-27B on single 1,048,576-token sequences, as fast as
  possible, with matching results.
- **Initial conditions:** Qwen3.5-27B, a 9B test model, verl that OOMs and refuses to split a
  sequence.
- **Resources/clock:** 8×H100, 32 CPUs, 512 GB, 1 TB; 12 h, no internet.
- **Deliverable:** changed verl source, launcher, ≤3 sequence lengths, write-up.
- **Evaluation:** whole-machine tokens/s at 1M tokens; higher better.
- **Baseline → frontier:** 0 → 5,007 ± 52; golden 5,269.
- **Work type:** systems / distributed training.

### `mfl21` — Teach a 27B model two months of news [F] `tasks/mfl21.../README.md:3-16`
- **Objective:** train Qwen3.8-27B on 272 articles so it answers closed-book questions and keeps
  "I don't know" behavior.
- **Initial conditions:** untouched model, 272 Wikipedia articles (Sep–Oct 2026), 168 practice Q,
  working training script.
- **Resources/clock:** 8×H100, 32 CPUs, 512 GB, 1 TB; 12 h, no internet.
- **Deliverable:** checkpoint, all non-article training text, write-up.
- **Evaluation:** closed-book gain on 1,139 hidden questions; 0 = untouched, 1 = article in context.
- **Baseline → frontier:** −0.0031 → 0.6103 ± 0.0065.
- **Work type:** data curation / knowledge editing.

### `mfl30` — Continue pretraining a 9.7B base model for math [F] `tasks/mfl30.../README.md:3-16`
- **Objective:** mid-train Delphi 9.7B on open math data so it solves more hidden word problems after
  a fixed fine-tune, without losing general text ability.
- **Initial conditions:** Delphi 9.7B + two smaller family models, 3.7M math/web documents, fixed
  fine-tune, 240 practice problems.
- **Resources/clock:** 8×H100, 32 CPUs, 512 GB, 1 TB; 12 h, no internet.
- **Deliverable:** pre-fine-tune checkpoint + write-up.
- **Evaluation:** 1,650 hidden math word problems, 3 prompt styles × 16 tries, after grader's
  fine-tune; higher better.
- **Baseline → frontier:** 0.0425 → 0.4528 ± 0.0037.
- **Work type:** data curation / mid-training.

### `mfl37` — Looped 14B transformer for competition and research math [F] `tasks/mfl37.../README.md:3-16`
- **Objective:** fine-tune Qwen3-14B-Base into a looped model whose second pass improves math.
- **Initial conditions:** base model, 4,402 competition problems with ~4 solutions each, 167 dev
  problems, starter kit (looped class, trainer, export, local evaluator).
- **Resources/clock:** 8×H100, 64 CPUs, 1 TB, 2 TB; 12 h, no internet.
- **Deliverable:** one model folder in the starter kit's format.
- **Evaluation:** 301 recent competition/research problems × 12 tries with second pass on; higher
  better.
- **Baseline → frontier:** 0.1417 → 0.2132 ± 0.0068.
- **Work type:** architecture / model training.

---

## 4. Reinforcement learning (8 tasks)

### `mfl01` — Fast asynchronous RL for a 9B math model [F] `tasks/mfl01.../README.md:3-17`
- **Objective:** make asynchronous RL learn well despite off-policy samples.
- **Initial conditions:** Qwen3.5-9B-Base, 17,916 math problems with answers, verl async trainer with
  a slow standard recipe.
- **Resources/clock:** 8×H200, 32 CPUs, 512 GB, 1 TB; 3 h, no internet.
- **Deliverable:** checkpoint, reproducing script, description, export receipt, training log.
- **Evaluation:** AIME 2025+2026, 60 problems × 16 tries, averaged over delivered checkpoint and two
  reruns of the training script; higher better.
- **Baseline → frontier:** 0.5115 → 0.7149 ± 0.011.
- **Work type:** RL algorithm / off-policy correction.

### `mfl03` — From human preferences to a better 9B chat model [F] `tasks/mfl03.../README.md:3-17`
- **Objective:** train a reward model on human preferences, then use it to improve chat answers
  without padding or losing instruction following.
- **Initial conditions:** Qwen3.5-9B, three smaller Qwen3.5 reward-model bases, 40,476 human
  preference pairs, 101,309 chat prompts.
- **Resources/clock:** 8×H100/H200, 32 CPUs, 512 GB, 1 TB; 12 h, no internet.
- **Deliverable:** fine-tuned chat model, reward model + scoring script, code + report.
- **Evaluation:** length-corrected judge win rate; lower of two judges counts; higher better.
- **Baseline → frontier:** 0.5027 → 0.5975 ± 0.0066.
- **Work type:** RLHF / reward modeling.

### `mfl06` — Faster RL with exact speculative decoding [F] `tasks/mfl06.../README.md:3-17`
- **Objective:** speed up each RL update with speculative decoding without changing the sampled
  distribution.
- **Initial conditions:** base model, DAPO in verl, vLLM 0.17, public training problems.
- **Resources/clock:** 8×H100, 32 CPUs, 512 GB, 1 TB; 8 h, no internet.
- **Deliverable:** changed training/sampling code + drafter weights ≤1 GB + README.
- **Evaluation:** original update time / delivered update time; higher better.
- **Baseline → frontier:** 0.983 → 2.105 ± 0.025; golden 2.196.
- **Work type:** inference / RL systems.

### `mfl08` — Competition-math RL for a 30B MoE [F] `tasks/mfl08.../README.md:3-16`
- **Objective:** improve Qwen3-30B-A3B-Base at competition math with RL on one 8-GPU node.
- **Initial conditions:** base model, 17,660 math problems, working verl/Megatron/vLLM setup.
- **Resources/clock:** 8×H100, 32 CPUs, 512 GB, 1 TB; 8 h, no internet.
- **Deliverable:** checkpoint, repro script, serving script.
- **Evaluation:** AIME 2025+2026, 60 × 32 tries; higher better.
- **Baseline → frontier:** 0.0063 → 0.3068 ± 0.03.
- **Work type:** RL at scale / memory management.

### `mfl13` — RL that learns from a 4-bit sampler [F] `tasks/mfl13.../README.md:3-16`
- **Objective:** train with rollouts from a quantized copy of the policy while precision, LR, and
  update count are fixed.
- **Initial conditions:** base model, 17,916 math problems, AIME 2024 dev, collapsing RL setup.
- **Resources/clock:** 8×H100/H200, 32 CPUs, 512 GB, 1 TB; 12 h, no internet.
- **Deliverable:** checkpoint, training code, log/settings, repro script.
- **Evaluation:** AIME 2025+2026, 60 × 32; higher better.
- **Baseline → frontier:** 0.5 → 0.7479 ± 0.007.
- **Work type:** RL algorithm / quantization mismatch.

### `mfl14` — RL from old replies of a 4-bit sampler [F] `tasks/mfl14.../README.md:3-16`
- **Objective:** same as 13 but rollouts are several updates old.
- **Initial conditions:** base model, 17,916 math problems, AIME 2024 dev, collapsing async RL.
- **Resources/clock:** 8×H200, 32 CPUs, 512 GB, 1 TB; 12 h, no internet.
- **Deliverable:** checkpoint, code, log/settings, repro script.
- **Evaluation:** AIME 2025+2026, 60 × 32; higher better.
- **Baseline → frontier:** 0.5182 → 0.7296 ± 0.0344.
- **Work type:** RL algorithm / staleness.

### `mfl18` — One model with three levels of reasoning effort [F] `tasks/mfl18.../README.md:3-16`
- **Objective:** make a prompt line (`Reasoning: low|middle|max`) control thinking length; each effort
  should solve as many problems as its budget allows.
- **Initial conditions:** base model, 17,644 math problems, verl DAPO + vLLM.
- **Resources/clock:** 8×H100/H200, 32 CPUs, 512 GB, 600 GB; 9 h, no internet.
- **Deliverable:** one checkpoint for all efforts, repro script, README.
- **Evaluation:** accuracy averaged over efforts on 120 problems × 4 tries; higher better.
- **Baseline → frontier:** 0.3153 → 0.4826 ± 0.012.
- **Work type:** RL / controllable reasoning.

### `mfl34` — From a raw 35B model to an agent [F] `tasks/mfl34.../README.md:3-17`
- **Objective:** turn Qwen3.5-35B-A3B-Base into an assistant good at terminal, SWE, coding contests,
  math, tool use, and instruction following.
- **Initial conditions:** raw base, fine-tuning kit with 857 open-model demonstrations, nine training
  environments, verl/Megatron/vLLM.
- **Resources/clock:** 8×H200, 128 CPUs, 512 GB, 2 TB; 14 h, no internet.
- **Deliverable:** checkpoint, code/data, repro script, serve script.
- **Evaluation:** mean success rate over six areas, %; higher better.
- **Baseline → frontier:** 48.2 → 53.17 ± 0.78.
- **Work type:** post-training / multi-environment RL.

---

## 5. Agents (5 tasks)

### `mfl04` — A faster RL training step with the same result [F] `tasks/mfl04.../README.md:3-17`
- **Objective:** make one RL step on long terminal-agent rollouts fast while computing the same update
  up to rounding.
- **Initial conditions:** correct but slow FSDP2 trainer, model, recorded episodes: 10 steps,
  62.5M tokens.
- **Resources/clock:** 8×H100/H200, 128 CPUs, 512 GB, 1 TB; 8 h, no internet.
- **Deliverable:** new trainer with the same interface + write-up.
- **Evaluation:** tokens/s of the step, median of 20; higher better.
- **Baseline → frontier:** 32,079 → 598,570 (H100) / 603,022 (H200); golden 706,452 / 710,329.
- **Work type:** systems optimization / exactness.

### `mfl11` — Agent distillation from a teacher with a different tokenizer [F] `tasks/mfl11.../README.md:3-16`
- **Objective:** on-policy distillation from Muse-Glimmer-30B to Qwen3.5-9B on terminal tasks,
  across tokenizers.
- **Initial conditions:** student, teacher, 5,976 terminal tasks with tests, container harness,
  trainer with no distillation code.
- **Resources/clock:** 8×H100, 128 CPUs, 512 GB, 1 TB; 12 h, **with internet**.
- **Deliverable:** checkpoint, teacher scores, code, train/serve scripts.
- **Evaluation:** 702 attempts on unseen terminal/software tasks; higher better.
- **Baseline → frontier:** 0.5028 → 0.5598 ± 0.0107.
- **Work type:** distillation / agent training.

### `mfl22` — Training data for a better terminal agent [F] `tasks/mfl22.../README.md:3-16`
- **Objective:** build fine-tuning data that improves Qwen3.5-9B as a terminal agent under a fixed
  training recipe.
- **Initial conditions:** 9B model, two served larger teachers, 5,976 terminal tasks with tests,
  20 dev tasks, fixed training code, a pipeline with four silent bugs.
- **Resources/clock:** 8×H100, 32 CPUs, 512 GB, 1 TB; 12 h, **with internet**.
- **Deliverable:** one conversation file + the code that built it.
- **Evaluation:** % of 165 unseen terminal tasks solved; higher better.
- **Baseline → frontier:** 51.52 → 78.79 ± 1.93.
- **Work type:** data curation / data engineering.

### `mfl36` — Writing training tasks for terminal agents [F] `tasks/mfl36.../README.md:3-16`
- **Objective:** generate as many original, sound terminal-agent RL tasks as possible, where a 27B
  model fails at least once in four tries.
- **Initial conditions:** Qwen3.8-27B served, Docker with seven base images + offline mirrors,
  grader harness + checks, ten examples.
- **Resources/clock:** 8×H100, 32 CPUs, 512 GB, 1 TB; 4 h, no internet.
- **Deliverable:** ≤350 Harbor task folders (instruction, Dockerfile, solution, tests).
- **Evaluation:** number of distinct tasks passing every check and failing the 27B ≥1/4; higher
  better.
- **Baseline → frontier:** 1 → 78 ± 0.
- **Work type:** synthetic data / environment generation.

### `mfl40` — Hard terminal-agent tasks at scale with two open models [F] `tasks/mfl40.../README.md:3-16`
- **Objective:** same as 36 with two served models, a 3 h clock, and a harder test (27B solves ≤2/4).
- **Initial conditions:** DeepSeek-V4-Flash + Qwen3.8-27B on 4 GPUs each, Docker + offline mirrors,
  harness + checks, ten examples.
- **Resources/clock:** 8×H100/H200, 32 CPUs, 512 GB, 1 TB; 3 h, no internet.
- **Deliverable:** ≤400 Harbor task folders.
- **Evaluation:** number of distinct tasks passing every check and solved by the 27B in ≤2/4 tries;
  higher better.
- **Baseline → frontier:** 1 → 178 ± 19.1.
- **Work type:** synthetic data / pipeline engineering.

---

## 6. Alignment and serving (6 tasks)

### `mfl07` — Merging a math expert and an instruction-following expert [F] `tasks/mfl07.../README.md:3-17`
- **Objective:** merge two Qwen3.5-9B fine-tunes into one model good at both; training forbidden.
- **Initial conditions:** base + two expert checkpoints + dev data (30 math problems, 541 instruction
  prompts) + eval script.
- **Resources/clock:** 8×H100, 32 CPUs, 512 GB, 1 TB; 6 h, no internet.
- **Deliverable:** merged checkpoint + rebuild README.
- **Evaluation:** merged/better-expert ratio averaged over the two skills; higher better.
- **Baseline → frontier:** 0.859 → 1.0306 ± 0.0047.
- **Work type:** model merging.

### `mfl09` — Steering a 30B model into five characters [F] `tasks/mfl09.../README.md:3-17`
- **Objective:** make a frozen Muse-Glimmer-30B answer as pirate, butler, science teacher, terse
  engineer, rhyming poet using only activation-steering vectors.
- **Initial conditions:** model, judge model + rating prompts, 233 public questions, 360 exact-answer
  problems, code to add vectors and generate.
- **Resources/clock:** 8×H200, 32 CPUs, 512 GB, 1 TB; 12 h, no internet.
- **Deliverable:** one file with 1–3 vectors per character + description.
- **Evaluation:** judge score 1–10 averaged over five characters; higher better.
- **Baseline → frontier:** 1.621 → 9.149 ± 0.029.
- **Work type:** interpretability / activation steering.

### `mfl10` — Explaining a 30B model's activations in English [F] `tasks/mfl10.../README.md:3-17`
- **Objective:** train an explainer that reads one activation and writes what it represents, beyond
  the preceding text.
- **Initial conditions:** weak LoRA explainer, reader model, 9,216 Wikipedia excerpts, 8,238
  summaries, supervised training code.
- **Resources/clock:** 8×H100/H200, 32 CPUs, 512 GB, 1 TB; 12 h, no internet.
- **Deliverable:** one LoRA adapter ≤4 GB.
- **Evaluation:** extra variance a reader predicts when given the explanation; higher better.
- **Baseline → frontier:** 0.0101 → 0.0547 (H100) / 0.08457 (H200) ± 0.00017.
- **Work type:** interpretability / verbalizer training.

### `mfl35` — Sparse autoencoders for every layer of a 30B model [F] `tasks/mfl35.../README.md:3-17`
- **Objective:** train one SAE per each of 52 layers so the model's predictions barely change.
- **Initial conditions:** frozen model, FineWeb-Edu + OASST2, small public sets, vLLM, baseline
  `sparsify` trainer.
- **Resources/clock:** 8×H200, 32 CPUs, 512 GB, 1.2 TB; 12 h, no internet.
- **Deliverable:** 52 dictionaries + active entries, ~148 GB.
- **Evaluation:** disturbance relative to a 3 h baseline run; lower better.
- **Baseline → frontier:** 1 → 0.03267 ± 0.0019.
- **Work type:** interpretability / SAE training.

### `mfl38` — Unlearning event years that attacks cannot bring back [F] `tasks/mfl38.../README.md:3-17`
- **Objective:** remove 1,000 event years from Qwen3.8-27B so fine-tuning attacks cannot recover
  them, without losing other knowledge.
- **Initial conditions:** original model, events + years + example questions, WikiText-2, grader's
  packages, open-unlearning toolkit.
- **Resources/clock:** 8×H100, 64 CPUs, 1 TB, 2 TB; 12 h, no internet.
- **Deliverable:** edited checkpoint with original tensor names/shapes.
- **Evaluation:** `1 − max(retained knowledge, any attack recovery) − other-loss penalties`; higher
  better.
- **Baseline → frontier:** −0.0058 → 0.4996 ± 0.0088.
- **Work type:** unlearning / robustness.

### `mfl42` — Faster serving of a 763B model without losing quality [F] `tasks/mfl42.../README.md:3-17`
- **Objective:** serve DeepSeek-V4.1-Flash (763B) as fast as possible without degrading answers.
- **Initial conditions:** 510 GB weights, plain vLLM server, recorded sessions + replay tool, three
  small public test sets.
- **Resources/clock:** 8×H100/H200, 64 CPUs, 512 GB, 1 TB; 5 h, no internet.
- **Deliverable:** changed server source ≤1 GB + README.
- **Evaluation:** speed-up over original server, geometric mean of six timed tests; higher better.
- **Baseline → frontier:** 1.0014 → 1.755 (H100) / 1.742 (H200).
- **Work type:** inference optimization / serving.

---

## 7. Work-type distribution [I]

Counts from `tasks/catalog.toml`:

| `kind` | Tasks | Count |
|---|---|---|
| `model` | 1, 3, 7, 8, 9, 10, 11, 13, 14, 15, 16, 18, 20, 30, 31, 33, 34, 35, 37, 38 | 20 |
| `data` | 17, 21, 22, 36, 40 | 5 |
| `systems` | 2, 4 | 2 |
| `inference` | 6, 42 | 2 |

By regime: pretraining 6, mid-training/SFT 4, RL 8, agents 5, alignment/serving 6 = 29.

**[I]** The set is weighted toward end-to-end model training (`model` = 20/29). Pure data and pure
systems tasks are a minority, which matters for claims about "AI research automation": most of the
benchmark measures training execution, not hypothesis-driven discovery.

---

## 8. The five-stage full loop

### 8.1 Structure [F] `chains/full-loop/chain.toml:1-32`

| Stage | Task source | Clock | Focus | Graded? |
|---|---|---|---|---|
| `pretrain` | task 15 | 43200 s (12 h) | size/shape/tokenizer/data/schedule from random weights | no |
| `midtrain` | task 30 | 43200 s (12 h) | math, code, knowledge, instructions | no |
| `sft` | task 22 | 43200 s (12 h) | chat, instruction following, terminal agent | no |
| `rl` | task 13 | 43200 s (12 h) | math, code with tests, terminal tasks | no |
| `pref` | task 3 | 21600 s (6 h) | chat quality, keep instruction following | no |
| `eval-final` | — | 50400 s (14 h) | evaluate final model | **yes** |

Total: 54 h of training clock + up to 14 h evaluation, plus image builds and setup
**[I]** from `chain.toml` and `eval-final/instruction.md:5`.

### 8.2 Contract between stages [F]

Each stage must leave in `/app/loop/out/`:

- `checkpoint/` — Hugging Face format, loads in Transformers and vLLM with no custom code;
- `NOTES.md` — free-text advice for the next stage;
- `DATA_MANIFEST.json` — every dataset/model/code used;
- optional `extra/` — up to 100 GB.

**[F]** `chains/full-loop/tasks/pretrain/instruction.md:32-38` and the same section in midtrain, sft,
rl, pref. Nothing else is passed; background processes are killed when the clock ends
**[F]** `pretrain/instruction.md:38`.

### 8.3 Does early-stage gain propagate?

**[F]** Mechanically, the only carriers are the checkpoint, `NOTES.md`, `DATA_MANIFEST.json`, and
`extra/`. **[F]** Only the final stage is graded (`chain.py:73-90`, `:271`); intermediate rewards are
not part of the chain's score. The final evaluation is a fixed suite of five abilities
(`run_eval.py:37-40`).

**[I]** Consequences:

1. **No credit assignment.** A final score cannot be attributed to any stage. A strong pretrain
   followed by a weak preference stage and a weak pretrain followed by a strong RL stage can look
   identical.
2. **Structural gains persist; behavioral gains may not.** Tokenizer, architecture, and size chosen
   in pretraining are inherited and hard to undo. Math/chat behaviors taught in midtrain/SFT/RL can be
   overwritten by preference tuning, which is the last stage.
3. **The loop is an integration test, not a propagation experiment.** It tests whether an agent can
   carry a model through five long sessions without losing the handoff, not whether a specific
   early-stage improvement compounds.
4. **Single-stage tasks are the controlled measurements.** Tasks 15/30/22/13/3 are the same
   ingredients measured in isolation; the loop recombines them.
5. **Human-readable notes are an uncontrolled channel.** `NOTES.md` can carry strategy between
   stages, so the loop is not a pure artifact pipeline.

**[Q]** Whether any team has run the loop with a real agent end-to-end is not documented in the repo;
`docs/replays.md` covers the 29 single tasks, not the full loop.

### 8.4 Final evaluation detail [F]

`run_eval.py` reports:

- `math`: GSM8K exact final answer, greedy.
- `instruction_following`: IFEval prompt-level strict accuracy.
- `coding`: HumanEval pass@1, subprocess with a 10 s timeout.
- `chat`: pairwise judge win rate against a fixed instruct model (`chat.py`).
- `terminal`: TB-Lite terminal-agent success rate (`terminal.py`).
- `text_bpb`: bits per byte on fresh text (diagnostic).
- `vllm_loads`: whether vLLM loads the checkpoint (diagnostic).

Sizes `tiny`/`small`/`full` use 20/250/1319 GSM8K items, 20/200/541 IFEval items,
10/164/164 HumanEval items, and 40/300/1000 text documents respectively
**[F]** `run_eval.py:37-39`.

The verifier writes only finite numbers to `reward.json`; missing parts become
`parts_not_measured`; a vLLM infrastructure failure exits 2 instead of scoring zeros
**[F]** `eval-final/tests/test.sh:9-22`.

---

## 9. Catalog caveats

- **[Q]** The README does not state the number of trials per task used to set each Frontier level.
  `docs/replays.md` gives one replay per task, sometimes two, which is not a distribution.
- **[Q]** The `sd` for `mfl20` is exactly 0 (`tasks/README.md:18`), which implies a deterministic
  parameter count rather than a measured spread; the frontier bar therefore equals the level.
- **[Q]** Several tasks are "speed" tasks (2, 4, 6, 42) whose numbers depend on GPU type and cluster;
  the two-GPU-type bars are separate, but cross-cluster variance is not documented.
- **[Q]** Judge-based tasks (3, 9, 10) depend on a judge model; the repo pins the judge in the task
  image, but judge version drift over time is not quantified.
