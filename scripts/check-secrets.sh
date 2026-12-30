#!/usr/bin/env bash
set -euo pipefail

mode="${1:-staged}"
failed=0

list_files() {
  if [[ "$mode" == "--tracked" || "$mode" == "tracked" ]]; then
    git ls-files
  else
    git diff --cached --name-only --diff-filter=ACMR
  fi
}

is_placeholder_env_example() {
  [[ "$1" == ".env.example" ]]
}

is_allowed_runtime_placeholder() {
  local path="$1"
  [[ "$path" == "logs/.gitkeep" || "$path" == "var/.gitkeep" || "$path" == "var/backups/.gitkeep" ]]
}

forbidden_path() {
  local path="$1"
  local base
  base="$(basename "$path")"

  if is_placeholder_env_example "$path"; then
    return 1
  fi

  if [[ "$base" == ".env" || "$base" == .env.* ]]; then
    return 0
  fi

  case "$base" in
    *.pem|*.key|*.p12|*.pfx|credentials.json|*-credentials.json|*service-account*.json|google-credentials*.json|google-cloud-credentials.json)
      return 0
      ;;
    *.dump|*.backup|*.sql.gz|*.sqlite|*.sqlite3|*.db)
      return 0
      ;;
  esac

  if [[ "$path" == logs/* || "$path" == var/* ]]; then
    if is_allowed_runtime_placeholder "$path"; then
      return 1
    fi
    return 0
  fi

  return 1
}

is_placeholder_value() {
  local value="$1"
  case "$value" in
    ""|replace-me|changeme|placeholder|0|INFO|pt|google|America/Sao_Paulo|whisper-large-v3-turbo)
      return 0
      ;;
  esac
  return 1
}

looks_like_secret() {
  local content="$1"

  if grep -Eq 'BEGIN ([A-Z0-9]+ )?PRIVATE KEY' <<<"$content"; then
    return 0
  fi
  if grep -Eq 'AKIA[0-9A-Z]{16}' <<<"$content"; then
    return 0
  fi
  if grep -Eq 'ghp_[A-Za-z0-9]{20,}' <<<"$content"; then
    return 0
  fi
  if grep -Eq 'github_pat_[A-Za-z0-9_]{20,}' <<<"$content"; then
    return 0
  fi
  if grep -Eq 'xox[baprs]-[A-Za-z0-9-]{10,}' <<<"$content"; then
    return 0
  fi
  if grep -Eq 'sk-[A-Za-z0-9]{20,}' <<<"$content"; then
    return 0
  fi
  if grep -Eq '[0-9]{8,12}:[A-Za-z0-9_-]{30,}' <<<"$content"; then
    return 0
  fi

  local url
  while IFS= read -r url; do
    [[ -z "$url" ]] && continue
    local password="${url#*://}"
    password="${password#*:}"
    password="${password%%@*}"
    if ! is_placeholder_value "$password"; then
      return 0
    fi
  done < <(grep -Eo 'postgres(ql)?://[^/@[:space:]"'\'']+:[^@[:space:]"'\'']+@[^[:space:]"'\'']+' <<<"$content" || true)

  return 1
}

scan_env_example() {
  local path="$1"
  local line key value

  while IFS= read -r line || [[ -n "$line" ]]; do
    line="${line%$'\r'}"
    [[ "$line" =~ ^[[:space:]]*# ]] && continue
    [[ -z "${line// }" ]] && continue
    if [[ "$line" =~ ^([A-Z0-9_]+)=(.*)$ ]]; then
      key="${BASH_REMATCH[1]}"
      value="${BASH_REMATCH[2]}"
      value="${value%$'\r'}"
      case "$key" in
        TELEGRAM_BOT_TOKEN|GROQ_API_KEY|OPENAI_API_KEY|ANTHROPIC_API_KEY|VOYAGE_API_KEY|CARTESIA_API_KEY|OPENROUTER_API_KEY|GOOGLE_APPLICATION_CREDENTIALS|CONVERSATION_MODEL|EMBEDDING_MODEL|TTS_VOICE|DATABASE_URL)
          if [[ "$key" == "DATABASE_URL" ]]; then
            if looks_like_secret "$value"; then
              printf 'secret scan refused %s: %s is not a placeholder\n' "$path" "$key" >&2
              failed=1
            fi
          elif ! is_placeholder_value "$value"; then
            printf 'secret scan refused %s: %s is not a placeholder\n' "$path" "$key" >&2
            failed=1
          fi
          ;;
      esac
    fi
  done < "$path"
}

scan_file_content() {
  local path="$1"
  local content

  if [[ ! -f "$path" ]]; then
    return 0
  fi

  if is_placeholder_env_example "$path"; then
    scan_env_example "$path"
    return 0
  fi

  if grep -Iq . "$path" 2>/dev/null; then
    content="$(cat "$path")"
  else
    return 0
  fi

  if [[ "$path" == tests/* ]]; then
    if grep -Eq 'BEGIN ([A-Z0-9]+ )?PRIVATE KEY|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}' <<<"$content"; then
      printf 'secret scan refused %s: obvious secret value\n' "$path" >&2
      failed=1
    fi
    return 0
  fi

  if looks_like_secret "$content"; then
    printf 'secret scan refused %s: obvious secret value\n' "$path" >&2
    failed=1
  fi
}

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  printf 'secret scan requires a git working tree\n' >&2
  exit 1
fi

while IFS= read -r path; do
  [[ -z "$path" ]] && continue

  if forbidden_path "$path"; then
    printf 'secret scan refused %s: forbidden secret or private runtime path\n' "$path" >&2
    failed=1
    continue
  fi

  scan_file_content "$path"
done < <(list_files)

if [[ "$failed" -ne 0 ]]; then
  printf 'secret scan failed. Rotate any leaked key and keep secrets out of git.\n' >&2
  exit 1
fi

printf 'secret scan passed\n'
