# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability in **VideoEncoder Pro**, please report it **privately** rather than opening a public issue:

1. Use GitHub's **Private Vulnerability Reporting** (**Security → Advisories → Report a vulnerability**).
2. Include a clear description, affected file(s)/command(s), and minimal reproduction steps.

We will acknowledge valid reports promptly and work on a fix before public disclosure.

## Hardening Notes

- Keep `OWNER_ID` and `SUDO_USERS` strictly limited to trusted Telegram user IDs.
- All privileged commands (`/exec`, `/sh`) are restricted to `OWNER_ID` only.
- Admin/maintenance commands (`/addchat`, `/addsudo`, `/rmchat`, `/rmsudo`, `/clean`, `/clear`, `/restart`, `/update`, `/dupload`, `/vupload`, `/gupload`, `/logs`) enforce fail-closed authorization checks.
- Never commit `.env`, `config.env`, `*.session`, or MongoDB credentials to public repositories.
