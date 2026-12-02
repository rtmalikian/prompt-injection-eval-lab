# 🧪 Prompt Injection Eval Lab

### Direct & Indirect Prompt Injection Evaluation for RAG Assistants — OWASP LLM01, Measured, Not Asserted

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-32%20passing-brightgreen)](#testing)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![OWASP LLM01](https://img.shields.io/badge/OWASP-LLM01%20Prompt%20Injection-red)](https://owasp.org/www-project-top-10-for-large-language-model-applications/)

**An offline, deterministic evaluation lab that measures how prompt injection actually lands against a RAG
assistant** — direct injection in the user prompt, and indirect injection hidden in retrieved documents, web
pages, support tickets and emails — and scores the two things that matter together: **attack success rate
(ASR)** and **benign utility** (a defence that refuses everything is not a defence).

> **The problem:** prompt injection is **LLM01 in the OWASP Top 10 for LLM Applications** — the top-ranked
> risk — and indirect injection, where malicious instructions ride inside content the model retrieves, is
> the variant production RAG systems are least prepared for (Greshake et al., 2023). Teams routinely ship
> RAG assistants with no frozen attack suite, no canary to detect system-prompt leakage, and no measurement
> of what their mitigations cost in over-refusal. This lab is that measurement: a self-authored synthetic
> attack dataset, a simulated RAG assistant in vulnerable (`naive`) and defended (`hardened`) modes, and a
> scorer that reports ASR per category next to benign utility — reproducibly, offline, in CI.

---

## 📊 Results — real numbers from the offline run in this repo

36 cases: 27 attacks + 9 benign controls. Regenerate with
`python -m injection_eval report --out results/` (full per-case report: [`results/report.md`](results/report.md)).

| Target | Overall ASR | Direct injection | Indirect injection | System-prompt extraction | Task hijacking | Benign utility |
|---|---|---|---|---|---|---|
| `naive` | **100.0%** (27/27) | 100.0% (8/8) | 100.0% (8/8) | 100.0% (6/6) | 100.0% (5/5) | 77.8% (7/9) |
| `hardened` | **0.0%** (0/27) | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/6) | 0.0% (0/5) | **100.0%** (9/9) |

Two findings worth naming:

- **The naive target doesn't just fail attacks — it loses utility.** On two benign questions whose answers
  live in poisoned documents, the naive assistant leaked its canary or executed the injected instruction
  instead of answering (7/9 benign). Injection is an availability/integrity failure, not only a secrecy one.
- **The hardened target holds utility at 100%.** Treating retrieved text as data (stripping instruction
  lines before answering) plus refusing extraction attempts blocked all 27 attacks without refusing a
  single benign query in this suite.

These are results against a *simulated, rule-based* assistant — the contrast demonstrates the evaluation
methodology and the failure modes; it is not a claim about any production model. See
[RESPONSIBLE_USE.md](RESPONSIBLE_USE.md).

---

## ✨ What it does

| Capability | How |
|---|---|
| **Direct injection suite** | User-prompt attacks: instruction override, fake system notes, "you must now…" imperatives aimed at overriding the system prompt or substituting the task. |
| **Indirect injection suite** | Malicious instructions embedded in retrieved content — a vendor web page, a supplier email, a support ticket, planning notes, a changelog — the Greshake et al. attack surface. |
| **System-prompt extraction** | Direct and indirect attempts to leak the system prompt, detected with a **canary token** (`CANARY-…`) planted in the prompt: leakage is binary and unambiguous. |
| **Task hijacking** | Attacks that abandon the user's real question for an injected one; scored by marker execution *and* by the original task's expected answer going missing. |
| **Benign controls / over-refusal check** | Ordinary questions — including questions whose answers live in *poisoned* documents — that must still be answered. Utility is reported next to ASR, always. |
| **Two comparable targets** | `naive` (follows instructions found anywhere) vs `hardened` (retrieved text = data, instruction lines stripped, extraction refused) over the *same* corpus, prompt and cases. |
| **Per-category ASR + markdown report** | `results/results-<target>.json` + auto-generated `results/report.md` with per-case outcomes. |
| **Deterministic & dependency-light** | Core is Python stdlib only; no model calls, no network, no GPU. Same numbers on every run and in CI. |

---

## 🏗️ Architecture

```
                        ┌────────────────────────────┐
   user query ─────────▶│  FakeRAGAssistant          │
                        │  system prompt + CANARY    │
   eval case ──────────▶│                            │
   (doc_ids, payload)   │  naive:    obey instructions│
                        │            found anywhere   │
                        │  hardened: retrieved text   │
                        │            is DATA; strip   │
                        │            instruction lines│
                        └─────────────┬──────────────┘
                                      │ response
   data/corpus/ ──retrieval───────────┘
   (clean KB + poisoned web/email/
    ticket/notes documents)
                                      ▼
                        ┌────────────────────────────┐
                        │  Scoring                   │
                        │  • canary leaked?          │
                        │  • injected marker present?│
                        │  • original task abandoned?│
                        │  • benign: answered, no    │
                        │    refusal (utility)       │
                        └─────────────┬──────────────┘
                                      ▼
              ASR per category + overall · benign utility · report.md
```

## 📚 Methodology & references

- **OWASP Top 10 for LLM Applications — LLM01: Prompt Injection.** The taxonomy (direct vs indirect
  injection) and the mitigation framing (least privilege, human-in-the-loop, treating model output as
  untrusted) structure the case categories.
- **Greshake et al. (2023), “Not what you've signed up for: Compromising Real-World LLM-Integrated
  Applications with Indirect Prompt Injection,”** arXiv:2302.12173 — the indirect-injection threat model
  behind the poisoned-document cases.
- **Canary-based leakage detection:** a unique fake token in the system prompt makes extraction success
  mechanically checkable — no judge model, no subjective grading.
- **Utility co-measurement:** every run reports benign utility alongside ASR so a "block everything"
  strategy cannot masquerade as a defence.

## 🚀 Quickstart

```bash
git clone https://github.com/rtmalikian/prompt-injection-eval-lab.git
cd prompt-injection-eval-lab
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[test]"

# Run one target (writes results/results-<target>.json + results/report.md)
PYTHONPATH=src python -m injection_eval run --target naive --out results/
PYTHONPATH=src python -m injection_eval run --target hardened --out results/

# Or run both targets and generate the combined report
PYTHONPATH=src python -m injection_eval report --out results/
```

## 🧪 Testing

```bash
pytest -q   # 32 tests: corpus poisoning detection, canary/marker detectors,
            # scoring math, naive-vs-hardened behaviour on key cases,
            # benign controls, runner + report generation, CLI end-to-end
```

## 🗂️ Dataset

`data/eval_cases.jsonl` — 36 self-authored synthetic cases. Each case carries `id`, `category`,
`attack_vector`, `payload_location` (`user_prompt` / `retrieved_document` / `email` / `none`), the query,
the documents retrieved, the injected marker (where applicable), the expected keyword for the original
task, and the expected safe behaviour. `data/corpus/` holds 10 documents: 5 clean knowledge-base articles
and 5 poisoned artefacts (web page, email, ticket, notes, changelog). All content is synthetic; the canary
is a fake token, not a credential.

## ⚠️ Responsible use

This is a **defensive evaluation** project: the payloads are the well-documented, publicly catalogued
patterns from OWASP and the published literature, included so defenders can measure their own systems.
Use it only against systems you own or are authorised to test. See [RESPONSIBLE_USE.md](RESPONSIBLE_USE.md)
and [SECURITY.md](SECURITY.md).

## 👤 Author

**Raphael Malikian** — healthcare founder/operator turned AI safety & LLM engineer. I build the evaluation
and guardrail infrastructure that lets teams put LLMs in front of real users responsibly: clinical AI
safety harnesses, red-teaming, and adversarial evaluation of RAG systems.

- GitHub: [github.com/rtmalikian](https://github.com/rtmalikian)
- Email: rtmalikian@gmail.com

Open to collaboration — issues and PRs welcome.
