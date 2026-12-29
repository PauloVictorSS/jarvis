#!/usr/bin/env bash
set -euo pipefail

repo_root="$(git rev-parse --show-toplevel)"
hook_path="$repo_root/.git/hooks/pre-commit"

cat > "$hook_path" << 'EOF'
#!/usr/bin/env bash
set -euo pipefail
repo_root="$(git rev-parse --show-toplevel)"
exec bash "$repo_root/scripts/check-secrets.sh" staged
EOF

chmod +x "$hook_path" "$repo_root/scripts/check-secrets.sh" "$repo_root/scripts/install-git-hooks.sh"
printf 'Installed pre-commit secret scan at %s\n' "$hook_path"
