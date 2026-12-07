# YamlLintCI

Zero-dependency YAML and GitHub Actions workflow security/hygiene linter for CI/CD.

## Rules

- `YL001` (`HIGH`) — Tab indentation detected (invalid in YAML).
- `YL002` (`MEDIUM`) — Trailing whitespace or unquoted `on:` key ambiguity in workflows.
- `YL003` (`HIGH`) — Unpinned GitHub Action (`uses: org/action@main` or `@master` instead of `@vN` or SHA).
- `YL004` (`MEDIUM`) — GitHub Actions workflow missing top-level `permissions:` least-privilege block.
- `YL005` (`HIGH`) — Potential shell injection via untrusted `${{ github.event.* }}` inside `run:` blocks.

## Installation

```bash
pip install -e .
```

## Usage

```bash
yamllintci check .github/workflows/ --fail-on high --json
```
