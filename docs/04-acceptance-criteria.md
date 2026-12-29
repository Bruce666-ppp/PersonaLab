# Acceptance matrix

Run with no model, no key and an isolated local fixture. Record actual outcomes in PROGRESS and release QA notes. A missing check stays NOT RUN.

|IDs|Exercise|Evidence required|
|---|---|---|
|1–5|Boot, create project, enter permitted URL, select or create persona and save observable task|API responses and working controls|
|6–9|Navigate Chromium, fill and click, check success, failure and timeout|Step records, screenshot bytes and independent outcomes|
|10–13|Export, repeat, compare, cancel and reload|HTML and JSON, deltas, terminal states and persisted history|
|14–15|Run application through real UI without paid configuration|Browser E2E|
|16|Build separate static site under /PersonaLab/|Production bundle and preview|
|17|Exercise hostile input, DNS, redirects, cross-origin requests, spend and action guards|Negative tests|
|18|Follow documented startup path|Local smoke test|

Advanced checks cover concurrent isolation, trend interpretation, local vision, PDF and Pages deployment separately. Never promote on the strength of simulated model responses.
