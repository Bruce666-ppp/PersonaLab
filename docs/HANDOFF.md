# Maintainer handoff

Branch feature/persona-lab-v1 starts at main c4bce29. The eight rounds are described in [PROGRESS](PROGRESS.md). Release status is 1.0.0-rc.1.

- Start with the [setup guide](../README.md) and the Northline fixture. Production API and static client share one origin. One process owns the queue and recovery.
- API, contracts and storage live in lab/app.py, lab/models.py and lab/store.py. Browser and request restrictions live in lab/browser.py, lab/network.py and lab/policy.py.
- lab/agent.py and lab/planners.py implement planning, observation and verification. lab/queue.py, lab/evaluation.py, lab/runs.py and lab/reports.py cover concurrency, data, comparison and exports.
- web/src holds the working app. web/site holds the static tour. Build both before running the complete [checks](../CONTRIBUTING.md).
- The verified local pathways and limits are in [05-verification](05-verification.md). Live AI inference, Docker runtime and publication require independent validation.

Next checks are to run the Compose demo on a user-namespace-capable host, evaluate a chosen local vision model with a disposable page and review the draft PR. Use synthetic content. Obtain separate approval for paid use, final release, merge and publication.

If synchronization is interrupted, inspect the branch and remote before proceeding with these commands. Do not force push or create a duplicate PR.

```sh
git status -sb
git fetch origin
git log --oneline origin/main..HEAD
git push -u origin feature/persona-lab-v1
gh pr create --draft --base main --head feature/persona-lab-v1
```
