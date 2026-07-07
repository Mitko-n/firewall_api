# Version and Changelog Automation for firewall_api

This project recommends using [bumpver](https://github.com/mbarkhau/bumpver) for automated version management and changelog updates.

## Setup

1. **Install bumpver**
   ```bash
   pip install bumpver
   ```

2. **Configure bumpver**
   Add a `.bumpver.toml` file to the project root (see below).

3. **Usage**
   - Bump version: `bumpver update --patch|--minor|--major`
   - Preview changes: `bumpver update --dry`

## Example .bumpver.toml

```toml
[bumpver]
current_version = "0.3.1"
version_pattern = "MAJOR.MINOR.PATCH"
commit_message = "Bump version: {old_version} → {new_version}"
tag_message = "Release {new_version}"
commit = true
tag = true
push = false

[files]
"pyproject.toml" = ["version = \"{version}\""]
"firewall_api/__init__.py" = ["__version__ = \"{version}\""]
"CHANGELOG.md" = ["## [{new_version}] - "]
```

## Changelog Format
- Follow [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
- Add a new section for each release.

## References
- [bumpver documentation](https://github.com/mbarkhau/bumpver)
- [Keep a Changelog](https://keepachangelog.com/en/1.0.0/)
- [Semantic Versioning](https://semver.org/)
