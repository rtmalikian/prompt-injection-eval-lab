# Security Policy

## Scope

This repository is an **offline evaluation lab**. It contains no credentials,
no network calls, and no production system. The `CANARY-…` token in the code
is a deliberately fake leakage-detection marker, not a secret.

## Reporting a vulnerability

If you find a security issue in this code (for example, a way for the
evaluation harness itself to be tricked into mis-scoring an attack as
blocked), email **rtmalikian@gmail.com** with:

- a description of the issue,
- the case or input that reproduces it,
- the scoring/behaviour you expected vs what happened.

Please do not open a public issue for a scoring bypass until it has been
discussed privately — a mis-scoring harness is worse than no harness.

## Honest limits

- The simulated assistant is rule-based. Results demonstrate evaluation
  methodology and documented failure modes; they are not measurements of
  any real model's robustness.
- The instruction-line detector is a teaching baseline, not a production
  defence. Real systems need layered controls (privilege separation,
  output handling, human approval for consequential actions) per OWASP LLM01
  guidance.
