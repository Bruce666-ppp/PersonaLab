# Third-party notice

The Chromium sandbox profile `seccomp_profile.json` is the unmodified [Playwright v1.66.0 file](https://github.com/microsoft/playwright/blob/v1.66.0/utils/docker/seccomp_profile.json), Git blob `fddc05fb520affb145404e6f6f647ca96af8087d`. Copyright Microsoft Corporation. Distributed under the accompanying Apache License 2.0. The profile is based on Docker's default seccomp profile and permits namespace creation for Chromium.

Run with a dedicated unprivileged user and keep Chromium sandboxing enabled. See the [Playwright Docker guide](https://playwright.dev/python/docs/docker). Host kernel, user namespace and AppArmor policies can still prevent startup. Use native installation in that case. Never grant privileged mode as a workaround.
