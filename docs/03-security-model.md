# Boundaries and risk register

Use only on authorized, non-sensitive, read-only test surfaces. Single-user localhost is the trust boundary. Other programs on this machine are trusted. Never supply credentials, session links or real form data.

- SSRF and rebinding are high risk. Follow [OWASP guidance](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) on address checks and redirects. Pin the connection to a checked address, validate each request, restrict origins and reject private destinations. Local development needs an exact loopback exception.
- Treat target code, DOM, attributes, model output and screenshots as hostile. Never execute model code. Restrict operations and identifiers, escape reports, enforce server-side policy independently of instructions.
- Clicking or even visiting a URL can change server state. Limit methods, remove credentials and deny risky actions. Only use known safe targets, preferably a disposable staging environment. Isolate untrusted sites in a dedicated OS sandbox with restricted egress.
- Screenshots may contain sensitive text. Store locally with controls for retention. Never upload implicitly. Funding an API, sharing a report or enabling model transmission requires an operator decision.
- Bound work and retries. Reject stale jobs on restart. No automatic recovery that repeats an action with effects. Browser bugs, malicious GET endpoints and resource exhaustion remain risks.
