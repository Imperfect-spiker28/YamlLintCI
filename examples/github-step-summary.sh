#!/usr/bin/env bash
echo '### YamlLintCI Verification' >> "$GITHUB_STEP_SUMMARY"
pytest -q >> "$GITHUB_STEP_SUMMARY"
