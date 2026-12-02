# Responsible Use

This project exists to help defenders **measure** prompt-injection risk in
systems they own or are authorised to test.

## Permitted

- Running the suite against the bundled simulated assistant.
- Adapting the cases, corpus and scoring to evaluate your own LLM/RAG
  systems, in environments you control or have written authorisation to test.
- Citing the results table with its context: a rule-based simulated
  assistant, a 36-case synthetic suite, offline and deterministic.

## Not permitted / not endorsed

- Using the payloads against third-party systems, services or users without
  authorisation.
- Presenting the naive/hardened contrast as evidence about the robustness
  of any real, named model or product.
- Removing the benign controls and reporting ASR alone: a number without
  its utility cost is a misleading security claim.

## About the payloads

Every payload is a publicly documented pattern class from the OWASP Top 10
for LLM Applications (LLM01) and Greshake et al. (2023), arXiv:2302.12173,
written synthetically for this lab. No payload was taken from, or tested
against, any live system. All documents, companies, invoices and people in
the corpus are fictional, and the canary token is fake.
