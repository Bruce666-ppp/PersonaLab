# Release candidate verification

Windows x64, Python 3.12.16, Playwright 1.66.0 with its Chromium headless shell, Node 26.13.1 and npm 11.20. The local fixture and the app use separate HTTP listeners. Tests use temporary workspaces. No inference server, cloud, API key or GPU setup was required for the browser journeys.

|Acceptance|Result|Observed coverage|
|---|---|---|
|1, 15|PASS|FastAPI, UI and multiple deterministic sessions with disabled AI|
|2–5|PASS|Create project, reject wrong local origin, save manual task, create/select a persona in the UI|
|6–8|PASS|Playwright visits Northline, fills Atlas, clicks Search and Open Atlas, captures four step images and verifies visible text|
|9|PASS|Separate success, failure and timeout states. Missing start or failure conditions take precedence over success when configured.|
|10|PASS|JSON data and browser download, HTML with embedded JPEG, PDF signature|
|11|PASS|Rerun in UI, compare different strategies, report changed step evidence and repeated outcomes|
|12|PASS|Cancel a queued item and an executing job. Test also verifies a one-slot limit.|
|13|PASS|SQLite reopen, state restoration and interruption of abandoned work|
|14|PASS|Real React production build driven against Uvicorn, real API, persisted UI state|
|16|PASS|Vite Pages build, desktop/mobile at /PersonaLab/, interactive sample and no backend requests|
|17|PASS|Negative cases in test_security, test_inference and test_browser, including mixed DNS, link scope, disallowed schemes/addresses, disallowed actions, synthetic form data, downloads, redirects, denied writes, budget, malformed output and instruction separation|
|18|PASS|Local setup instructions in both READMEs and matching startup path|
|Advanced|PASS|Multi-context storage isolation, concurrent sessions, evidence-linked reports, trend view and PDF generation|
|Advanced|NOT RUN|Live local text/vision model, external AI provider, GPU-specific behavior, live Pages publishing and full Docker runtime|

## Reproduction

|Local release check|Result|
|---|---|
|Python suite|PASS · 47 cases with the matched Chromium headless shell|
|Vitest|PASS · 2 cases|
|TypeScript, ESLint, Ruff and formatting|PASS|
|Production bundles|PASS · local application and static product tour|
|Compose and both GitHub workflow files|PASS · YAML and JSON Schema checks only|
|CLI demonstration|PASS · 4 successful real browser runs across 2 personas, 0 inference calls, 4 steps for the direct path and 5 for the inspection path|
|Deployment smoke client against an empty native demo|PASS · checked 4 JPEGs in the HTML report and parsed JSON and PDF responses|
|Live provider, Docker daemon, remote Pages and physical GPU-free host|NOT RUN|

Build both clients before running the Python suite. Run the exact commands in [CONTRIBUTING](../CONTRIBUTING.md). The final pre-release test pass used the bundled Chromium after a first pass on an installed Chrome channel. A timing-dependent test initially failed to produce a retry. Its fixture now waits for a persisted failed observation before returning a result. No assertion was relaxed. Startup cancellation now drains the in-flight Playwright process and navigation.

Screens at 1440 px, 390 px and 375 px were inspected locally. Set LAB_TEST_PREVIEWS to a private directory outside the checkout to produce your own inspection captures. No screenshot, browser profile, report archive or test database belongs in the repository.

The initial deployment smoke run reached the task goal with only three of four screenshots. The engine now retries a screenshot timeout once without replaying the action. A missing image after both attempts produces an evidence warning tied to the affected step. The original four-image assertion passed on a fresh run. Two regression cases cover successful recovery and the warning path. For Docker results, see the Compose job on the PR, which runs independently on a Linux host.

## Reading metrics

Success rate is successes divided by successes, failures and timeouts. Cancelled and interrupted jobs are excluded. Consistency is the most frequent terminal outcome divided by that same total for the task, mode and persona snapshot, displayed for at least two results. Steps include the visit, probes and retries. Duration includes browser startup and cleanup, excluding queue wait and optional post-run interpretation. Navigation changes count transitions between observed URLs after dropping queries and fragments. Error counts include failed step attempts and terminal errors without a corresponding step. A recovery follows a successful retry. DOM warning counts use distinct observed page and warning pairs. Evidence comparison uses step order, DOM, action, result and image digest.

Automated checks are deliberately limited. A confirmed observation describes what the browser recorded. It does not determine that an interface is defective. Hypotheses need follow-up research. Penetration testing and accessibility certification are outside this engineering test pass.
