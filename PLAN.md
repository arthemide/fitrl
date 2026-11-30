# Refactor plan

Findings from the architecture review (2026-07-02), ordered by priority.

## 0. Pipeline interface: lean CLI, then DVC

Two layers, built in this order:

### 0a. `fitrl` CLI (typer) — the user-facing front door

- [x] One command per pipeline step: `parse`, `annotate`, `split`,
  `dataset`, `train`, later `reward`, `grpo`, `eval`, `quantize`.
- [x] Config vs flags rule: physiology and paths live in the config file
  (HR_MAX, zones, data dirs — don't change between runs); experiment
  knobs are flags with config defaults (model name, window, LoRA rank).
- [x] Building the CLI forces the decoupling work in section 1: every
  hardcoded constant becomes a config field or flag.
- [x] `annotate` stays interactive here — it will never be a DVC stage.

### 0b. DVC pipeline — the dependency graph (Apache 2.0, no server)

- [ ] `dvc.yaml` stages wrap CLI calls (`cmd: fitrl dataset`) with
  declared deps/outs; `dvc repro` reruns only stale stages.
- [ ] `params.yaml` as the single config surface DVC watches for
  invalidation.
- [ ] Version raw `.fit` files, `output.csv`, and checkpoints via DVC
  remotes (own storage) — health data stays out of the git repo.
- [ ] Annotation output is a versioned *source* (like raw data), not a
  reproducible stage.
- [ ] Before writing `dvc.yaml`: sketch the full DAG from `output.csv`
  to `eval`, including the GRPO shape (SFT checkpoint → RL → new
  checkpoint → 3-way eval). It must stay a clean DAG.
- [ ] Optional: `dvc exp` for params+metrics tracking (may replace or
  complement trackio).

## 1. Decouple personal/infra hardcoding (open-source readiness)

- [ ] Make experiment tracking optional: `train.py` hard-fails without
  `TRACKIO_SPACE_ID`; fall back to `report_to="none"` when unset, and read the
  env inside `train()` instead of at import time.
- [ ] Move athlete profile (HR_MAX, zone boundaries) out of code into a
  user-facing config file; pipeline reads the profile, never constants.
- [ ] Make the base model a parameter. Default to an ungated small model
  (e.g. Qwen3 1.7B-class) instead of gated `meta-llama/Llama-3.2-3B-Instruct`.
- [ ] Un-weld Modal from the interface: `train.py` already runs standalone,
  expose a local/backend-agnostic `make train` path; Modal becomes one
  documented backend adapter among others.
- [x] Modal: stop baking `data/processed` into the image; use a volume
  (`fitrl-data`, filled via `make upload-data`) so dataset changes don't
  trigger image rebuilds (matters once GRPO iterates).

## 2. Feature representation (the project's thesis depends on it)

- [ ] Enrich `DayFeatures` beyond label/duration/dominant zone: aerobic
  efficiency trend, TSS, HR drift, days since last hard session,
  cumulative load. Current features can only encode scheduling habits,
  not recovery physiology.

## 3. Evaluation honesty

- [ ] Add non-LLM baselines to step 9: majority-class and logistic
  regression / GBM on the same window features. If RL doesn't beat them,
  we need to know.
- [ ] Check label distribution per split; decide on class weighting or at
  least report macro metrics.
- [ ] Add a decision-accuracy (per-class) eval; `load_best_model_at_end`
  currently selects on eval loss over a 3-token completion.

## 4. SFT/RL format consistency

- [ ] Verify the raw prompt/completion format (no chat template, dangling
  `{"decision":`) tokenizes identically at SFT time and GRPO sampling
  time; a mismatch here fails silently.

## Kept as-is (deliberate)

- `train.py` (pure TRL) / `modal_runner.py` (thin adapter) separation.
- Chronological split with embargo band and overlap assertion.
- SFT-on-own-labels as format warm-start only; decision quality is owned
  by the reward + GRPO steps.


Potential issue : Data transition between CPU and GPU during training