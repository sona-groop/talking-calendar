#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# Talking Calendar. Copyright (C) 2026 Carol and Josh (jhdrummer3).
# Installs Talking Calendar for you, with a menu entry: bash scripts/build-linux.sh
# On Sona and other systems with Nix it uses sona/install-local.sh, which also
# sets up the reminder helper. Elsewhere it uses scripts/linux-installer.sh.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if command -v nix-build >/dev/null; then exec bash sona/install-local.sh; fi
FROM_BUILD_LINUX=1 exec bash scripts/linux-installer.sh
