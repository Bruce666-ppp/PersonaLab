# Security

## V2 provider boundary

Only configure a trusted local Ollama instance or a public HTTPS provider under your control. Settings stores keys in process memory. The environment remains operator-managed. External connection tests cost one request and send synthetic JSON only. Explicitly shared runs can disclose objectives, control names, excerpts of page text, prior actions and persona attributes. Never put secrets or real personal data in a test. Cloud screenshots are disabled. Credential clearing does not edit the environment.

The model picks bounded actions by index. Page labels and screenshots are untrusted. Navigation checks cannot establish business intent. No approval override is provided for risky controls. Test authorized read-only staging surfaces. The local desktop instance secret, logs, evidence and reports must remain outside Git. Restrict filesystem access to the current user.

PersonaLab is a single-user local tool. Keep port 8000 on loopback. Never publish its API, point the runner at the control plane, forward the port to a shared network, reuse an authenticated browser or enter real credentials. Programs on the same machine are part of the trust boundary. Host, Origin and request checks do not authenticate local users.

## Before a run

Use authorized test environments with no sensitive data. Prefer an isolated machine or VM with independent egress controls for untrusted sites. The runner allows a narrow subset of browsing. An arbitrary target can still change state on a GET, fake a label, misrepresent DOM data, exhaust resources or exploit browser defects. Do not use it for checkout, account, medical, financial or production write flows.

- Network handling checks schemes, host, exact origin, DNS answers and redirects. It pins the socket address and requires normal TLS verification. Redirects are denied. The request broker sends GET requests without browser cookies, authentication or request bodies. Browser proxy and CSP restrictions supplement routing. They are not a complete OS firewall.
- Models select indices from operator-supplied steps. Site data and model output are untrusted. Validation and action policy remain mandatory even with a model. Never treat model suggestions or webpage text as operator permission.
- External use requires configuration, a positive daily call cap and explicit batch consent. Review the payload described in the README. An operator-controlled local inference service must really operate offline. Do not use a cloud proxy or a remotely hosted model behind the local URL.
- Keep credentials in process environment variables. Store the data root on a private volume. SQLite, images, DOM extracts and traces are not application-encrypted. Best-effort masking and text cleanup cannot identify every secret. Do not test private content. Review report exports before disclosing them.

## Reporting a problem

Use GitHub's private vulnerability reporting option for this repository if enabled, or a private maintainer channel. If unavailable, open a minimal issue requesting private contact without publishing sensitive details. Include the affected version, platform, expected boundary and a sanitized local reproduction. Do not submit keys, cookies, raw reports or third-party data. Rotate any exposed secret and stop affected sessions.

See the [risk register](docs/03-security-model.md) and the [Playwright profile notice](deploy/NOTICE.md).
