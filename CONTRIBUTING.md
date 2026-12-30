# Contributing

Develop on a short-lived branch. Use an isolated virtual environment with Python 3.12 and a compatible Node release such as 24. Install and test from the repository root.

```sh
python -m pip install -r requirements-dev.txt
python -m pip check
python -m playwright install --only-shell chromium
npm ci --prefix web --ignore-scripts --no-audit --no-fund
npm --prefix web run lint
npm --prefix web test
npm --prefix web run build
npm --prefix web run build:pages
python -m ruff check lab tests
python -m ruff format --check lab tests
python -m pytest -q
```

Use `python -m lab --demo` for the complete production build. The separate Vite development server starts with `npm --prefix web run dev` and proxies API requests to port 8000. Keep the API running. To preview the static build, run `npm --prefix web exec -- vite preview --mode pages` from the project checkout or `npx vite preview --mode pages` inside web, then visit the displayed /PersonaLab/ URL.

## Test conventions

CI also builds the image and runs an isolated Northline journey using the Compose demo. To reproduce on Linux, use a fresh checkout and a new Compose project name so the smoke check has an empty volume. Stop any other process using the local control port first. The check rejects populated workspaces. It neither uploads evidence nor pushes the image.

```sh
docker compose -p personalab-verify --profile demo up --build --wait --wait-timeout 150 demo
python tests/compose_smoke.py
docker compose -p personalab-verify --profile demo stop
```

Use the local HTTP fixture in lab/fixture.py and fresh temporary directories. Include a negative test for each new browser capability. Avoid timing-based sleeps for recovery gates. Keep all tests independent of a public target or live inference. Protocol stubs must be explicit. Server-side policy and observable success checks must remain authoritative.

Store frontend data contracts in web/src/data.ts, server types in lab/models.py and deterministic validators in lab/policy.py and lab/network.py. New settings need conservative defaults, documentation and tests. Never return a secret in a settings payload or diagnostic.

## Screenshots

Run both builds. Set LAB_TEST_PREVIEWS to a private directory outside the repository. Run `python -m pytest tests/test_ui.py tests/test_site.py -q`. Review the desktop dashboard, phone layout, task builder, report timeline and sample site. The application screenshots are from real local sessions. The product-site preview uses synthetic data. Share only reviewed, explicitly approved files. Keep evidence, databases, traces, local environment files and raw reports out of commits.

## Review

Describe observable behavior, test commands, outcomes and any unverified platform. Use a draft PR until review is complete. Changes to release status, Pages deployment or paid-provider access require separate maintainer decisions. See [SECURITY.md](SECURITY.md) for private reports.
