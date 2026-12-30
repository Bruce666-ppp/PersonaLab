# Security checks
Run pytest tests/test_security.py tests/test_validation.py tests/test_inference.py tests/test_explore.py. These cover hostile instructions, restricted destinations and controls, unavailable vision, unverified models, malformed responses, timeout, 429 and bounded requests. Test doubles do not contact cloud providers. Full regression includes cancellation, persistence and browser cleanup.

Do not grant access to private pages. A GET request may have unintended effects. Labels and screenshot masking cannot guarantee safety. Model suggestions never become executable code. Raw evidence stays local. Review it manually before sharing.
