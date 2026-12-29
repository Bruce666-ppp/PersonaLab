# Requirements and field notes

PersonaLab — AI UX Testing Agent. Different minds. Better experiences.

A researcher defines a task and observable result, chooses explicit strategies, then inspects evidence before drawing conclusions. A simulated path cannot establish what a population will do.

## Scope
- Core offline workflow includes local projects, editable hypotheses, typed tasks, Chromium, bounded queue, durable history, cancellation, comparison and HTML/JSON reports.
- Optional capabilities include model-assisted action selection, vision where supported, printable reports and a static demo.
- Excluded from this release are authenticated sessions, arbitrary scripts, account actions, third-party embeds and production multi-user hosting.

## Research and implications
- [Maze website tests](https://help.maze.co/articles/3802260279-website-test-setting-success-paths-in-a-website-test) use defined paths to classify outcomes. We check visible facts and retain each step. These runs have no human participants.
- [Browser Use](https://github.com/browser-use/browser-use) shows model-driven browsing. Our planner chooses from user-authorized operations within an exact origin.
- [Playwright routing](https://playwright.dev/python/docs/network) and [tracing](https://playwright.dev/python/docs/trace-viewer-intro) support inspectable real-browser runs. Use an independent network gate and local evidence.
- [axe-core](https://github.com/dequelabs/axe-core) provides a broader reference for accessibility testing. Initial checks cover a deliberately narrow DOM subset.
- [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs) support local JSON schema requests. Validate every result again before acting.
