# Security Policy for firewall_api

## Reporting a Vulnerability

If you discover a security vulnerability, please report it via GitHub Issues or by emailing the maintainer (see project metadata). Do **not** disclose security issues publicly until they have been reviewed and addressed.

## Supported Versions

Only the latest release is actively supported. Older versions may not receive security updates.

## Best Practices
- Never commit credentials, secrets, or sensitive data to the repository.
- Use `.gitignore` to exclude local config, credential, and environment files.
- Review dependencies for known vulnerabilities (e.g., with `pip-audit`).
- Enable branch protection and require reviews for pull requests.

## Responsible Disclosure

We appreciate responsible disclosure and will respond promptly to any security reports.
