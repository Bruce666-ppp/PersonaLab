# Boundaries and risk register

Use only on authorized, non-sensitive, read-only test surfaces. Single-user localhost is the trust boundary. Other programs on this machine are trusted. Never supply credentials, session links or real form data.

- SSRF and rebinding are high risk. Follow [OWASP guidance](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) on address checks and redirects. Pin the connection to a checked address, validate each request, restrict origins and reject private destinations. Local development needs an exact loopback exception.
- Treat target code, DOM, attributes, model output and screenshots as hostile. Never execute model code. Restrict operations and identifiers, escape reports, enforce server-side policy independently of instructions.
- Clicking or even visiting a URL can change server state. Limit methods, remove credentials and deny risky actions. Only use known safe targets, preferably a disposable staging environment. Isolate untrusted sites in a dedicated OS sandbox with restricted egress.
- Screenshots may contain sensitive text. Store locally with controls for retention. Never upload implicitly. Funding an API, sharing a report or enabling model transmission requires an operator decision.
- Bound work and retries. Reject stale jobs on restart. No automatic recovery that repeats an action with effects. Browser bugs, malicious GET endpoints and resource exhaustion remain risks.

## Implementation controls

The request broker validates every routed request and supplies bodies to Chromium via Playwright. It checks DNS results for public addresses and connects directly to one validated socket address using the requested hostname for HTTPS. Requests with credentials and sensitive-looking paths, nonstandard ports on public sites, unsafe schemes or foreign origins fail closed. All HTTP redirects are denied, including same-origin redirects. Explicit development access requires matching 127.0.0.1 and a port other than 8000. Responses omit cookies and use a restrictive CSP. Service workers, websockets, form submission and automatic browser downloads are disabled. Embedded scripts still run within the target page. Browser sandboxing and host-level isolation remain important.

Actions are limited to navigation, selected search controls, synthetic text values, a short list of non-submitting keys and read-only inspection. The runner checks the actual element before dispatch. Language-based risk filters cannot recognize every destructive endpoint. Only use sites you control or have authorization to test. The structured model can influence ordering among supplied actions. An optional local explanation references a recorded step and carries the Hypothesis label.

Media retention clears JPEG and trace files only. Database records and exported reports remain sensitive. Use private filesystem permissions, keep secrets in the environment and review exports offline.
