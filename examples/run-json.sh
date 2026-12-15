#!/usr/bin/env bash
set -euo pipefail
echo 'Running YamlLintCI checks'
pytest -q
