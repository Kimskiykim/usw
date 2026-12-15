#!/bin/sh

set -eu

MODE="all"
FORCE=0
CHECK=0

case "$#" in
  0)
    ;;
  1)
    if [ "$1" = "--force" ]; then
      FORCE=1
    elif [ "$1" = "--check" ]; then
      CHECK=1
    else
      MODE="$1"
    fi
    ;;
  2)
    MODE="$1"
    if [ "$2" = "--force" ]; then
      FORCE=1
    elif [ "$2" = "--check" ]; then
      CHECK=1
    else
      echo "Usage: ./install.sh [all|qwen|codex|claude] [--force|--check]" >&2
      exit 2
    fi
    ;;
  *)
    echo "Usage: ./install.sh [all|qwen|codex|claude] [--force|--check]" >&2
    exit 2
    ;;
esac

case "$0" in /*) installer=$0 ;; *) installer=./$0 ;; esac
# A launcher symlink may sit next to a different, complete distribution.
links=0
while [ -L "$installer" ]; do
  links=$((links + 1))
  if [ "$links" -gt 40 ]; then
    printf '%s\n' "USW cannot resolve installer: $0" >&2
    exit 1
  fi
  target=$(readlink -n "$installer" && printf .)
  target=${target%.}
  case "$target" in
    /*) installer=$target ;;
    *) installer=${installer%/*}/$target ;;
  esac
done
# Keep the physical directory intact even when its name ends in a newline.
ROOT_DIR=$(CDPATH= cd -P -- "${installer%/*}/" && printf '%s.' "$PWD")
ROOT_DIR=${ROOT_DIR%.}
SKILL_NAMES="usw-initialize-project usw-manage-handoff usw-create-flow usw-run-flow usw-find-flow usw-assess-flow"
LEGACY_SKILL_NAMES="usw-init usw-refine-task usw-execute-task usw-verify-task usw-route-task usw-refine-intent usw-plan-small-steps usw-explain-me usw-structured-review usw-brainstorm-solutions usw-manage-artifacts"
COMMAND_NAMES="usw-init.md usw-handoff.md usw-resume.md usw-reviewer-llm-critic.md usw-find-flow.md usw-assess-flow.md usw-scout.md usw-hypothesis-checker.md usw-bounded-implementer.md usw-coverage-checker.md"
LEGACY_COMMAND_NAMES="usw-route-task.md usw-refine-intent.md usw-plan-small-steps.md usw-explain-me.md"
QWEN_HOME_DIR="${QWEN_HOME:-${HOME}/.qwen}"
QWEN_SKILLS_DIR="$QWEN_HOME_DIR/skills"
QWEN_COMMANDS_DIR="$QWEN_HOME_DIR/commands"
CODEX_SKILLS_DIR="${HOME}/.agents/skills"
CODEX_HOME_DIR="${CODEX_HOME:-${HOME}/.codex}"
CODEX_COMMANDS_DIR="$CODEX_HOME_DIR/prompts"
CLAUDE_HOME_DIR="${CLAUDE_HOME:-${HOME}/.claude}"
CLAUDE_SKILLS_DIR="$CLAUDE_HOME_DIR/skills"
CLAUDE_COMMANDS_DIR="$CLAUDE_HOME_DIR/commands"

usage() {
  echo "Usage: ./install.sh [all|qwen|codex|claude] [--force|--check]" >&2
  exit 2
}

fail() {
  if [ "$CHECK" -eq 1 ]; then
    printf '%s\n' "USW cannot compare $1: $2" >&2
    exit 2
  fi
  printf '%s\n' "USW installation failed for $1: $2. The installation may contain a mixed version; check it before use." >&2
  exit 1
}

check_source_file() {
  entry="$1/$2"
  [ -f "$entry" ] || fail "$entry" "missing $3"
  # A link inside the payload may depend on a component we are about to remove.
  while [ "$entry" != "$1" ]; do
    [ ! -L "$entry" ] || fail "$entry" "symbolic link in required source path"
    entry=${entry%/*}
  done
}

check_sources() {
  for skill_name in $SKILL_NAMES; do
    check_source_file "$ROOT_DIR/skills" "$skill_name/SKILL.md" "skill source"
  done
  for command_name in $COMMAND_NAMES; do
    check_source_file "$ROOT_DIR/commands" "$command_name" "command source"
  done
  for script in usw-initialize-project/scripts/init_usw.py \
                usw-initialize-project/scripts/safe_access.py \
                usw-manage-handoff/scripts/handoff_state.py \
                usw-run-flow/scripts/run_flow.py; do
    check_source_file "$ROOT_DIR/skills" "$script" "required script"
  done
  for template in usw.yaml local/HANDOFF.md flows/examples/README.md \
                  flows/examples/chat-review.md flows/examples/dev-test.md \
                  flows/examples/plan-small-steps.md flows/examples/refine-intent.md \
                  change/design.md change/proposal.md change/spec.md change/tasks.md \
                  review/receipt.md task/task.md task/development-evidence.md \
                  task/testing-evidence.md; do
    check_source_file "$ROOT_DIR/skills" "usw-initialize-project/templates/$template" "required template"
  done
}

check_target() {
  target="$1"
  if [ "$FORCE" -eq 0 ] && { [ -e "$target" ] || [ -L "$target" ]; }; then
    echo "USW component is already installed at $target; refusing to overwrite it." >&2
    exit 1
  fi
}

# Both GNU and BSD stat report the link itself by default.
entry_id() {
  stat -c '%d:%i' "$1" 2>/dev/null || stat -f '%d:%i' "$1"
}

# Missing names cannot be compared by inode. Fold ASCII and treat unknown
# filesystem equivalences conservatively until a different segment rules them out.
possible_alias() {
  case "$1$2" in *[![:print:]]*) return 0 ;; esac
  [ "$1" = "$2" ]
}

check_future_path() {
  ancestor=$1
  prefix=
  while [ ! -d "$ancestor" ]; do
    segment=${ancestor##*/}
    case "$segment" in
      ''|.) ;;
      ..) fail "$1" "cannot determine source overlap" ;;
      *) prefix=$segment/$prefix ;;
    esac
    ancestor=${ancestor%/*}
    [ -n "$ancestor" ] || ancestor=/
  done
  [ . -ef "$ancestor" ] || return 0
  prefix=$(printf '%s' "$prefix" | tr '[:upper:]' '[:lower:]')
  pending=$future
  while [ -n "$pending" ]; do
    segment=${pending%%/*}
    pending=${pending#*/}
    case "$segment" in ''|.) continue ;; esac
    if [ -n "$prefix" ]; then
      possible_alias "$segment" "${prefix%%/*}" || return 0
      prefix=${prefix#*/}
    else
      for name in $2; do
        if possible_alias "$segment" "$name"; then
          fail "$path" "path may depend on future installation target $1/$name"
        fi
      done
      return 0
    fi
  done
}

# Check the directory entry itself, before following any link it contains.
check_path_step() {
  case "$1" in /*) parent=$1 ;; *) parent=$start/$1 ;; esac
  if [ -n "$future" ]; then
    check_future_path "$parent" "$2"
    return
  fi
  [ . -ef "$parent" ] || return 0
  for name in $2; do
    if [ "$part" != "$name" ]; then
      [ "./$part" -ef "./$name" ] || continue
      current=$(entry_id "./$part") || fail "$path" "cannot identify path entry"
      target_id=$(entry_id "./$name") || fail "$path" "cannot identify target entry"
      [ "$current" = "$target_id" ] || continue
    fi
    fail "$path" "source or destination depends on installation target $1/$name"
  done
}

check_install_path() (
  CDPATH=
  path=$1
  cd -P .
  start=$PWD
  future=
  case "$path" in /*) rest=$path/ ;; *) rest=$start/$path/ ;; esac
  cd /
  # A resolved endpoint alone loses dependencies on earlier links and '..'.
  while [ -n "$rest" ]; do
    part=${rest%%/*}
    rest=${rest#*/}
    case "$part" in ''|.) continue ;; esac
    if [ ! -e "./$part" ] && [ ! -L "./$part" ]; then
      export LC_ALL=C
      future=$(printf '%s/%s' "$part" "$rest" | tr '[:upper:]' '[:lower:]')
    fi
    case "$MODE" in all|qwen)
      check_path_step "$QWEN_SKILLS_DIR" "$SKILL_NAMES $LEGACY_SKILL_NAMES"
      check_path_step "$QWEN_COMMANDS_DIR" "$COMMAND_NAMES $LEGACY_COMMAND_NAMES" ;;
    esac
    case "$MODE" in all|codex)
      check_path_step "$CODEX_SKILLS_DIR" "$SKILL_NAMES $LEGACY_SKILL_NAMES"
      check_path_step "$CODEX_COMMANDS_DIR" "$COMMAND_NAMES $LEGACY_COMMAND_NAMES" ;;
    esac
    case "$MODE" in all|claude)
      check_path_step "$CLAUDE_SKILLS_DIR" "$SKILL_NAMES $LEGACY_SKILL_NAMES"
      check_path_step "$CLAUDE_COMMANDS_DIR" "$COMMAND_NAMES $LEGACY_COMMAND_NAMES" ;;
    esac
    if [ -L "./$part" ]; then
      [ -d "./$part" ] || fail "$path" "cannot resolve directory link"
      # Preserve trailing newlines in the link value across command substitution.
      link=$(readlink -n "./$part" && printf .) || fail "$path" "cannot read directory link"
      case "$link" in /*) cd / ;; esac
      rest=${link%.}/$rest
    elif [ -d "./$part" ]; then
      cd -P -- "./$part" || fail "$path" "cannot determine source overlap"
    else
      case "/$rest" in */../*) fail "$path" "cannot determine source overlap" ;; esac
      break
    fi
  done
  [ "$2" = target ] || exit 0
  # mkdir -p may create several directories. Check the nearest existing one.
  while :; do
    if [ . -ef "$ROOT_DIR/skills" ] || [ . -ef "$ROOT_DIR/commands" ]; then
      fail "$1" "target overlaps installation source"
    fi
    [ . -ef .. ] && break
    cd -P .. || fail "$1" "cannot determine source overlap"
  done
)

check_agent_targets() {
  skills_dir="$1"
  commands_dir="$2"
  check_install_path "$skills_dir" target
  check_install_path "$commands_dir" target
  for skill_name in $SKILL_NAMES; do
    check_target "$skills_dir/$skill_name"
  done
  for command_name in $COMMAND_NAMES; do
    check_target "$commands_dir/$command_name"
  done
  for legacy_skill_name in $LEGACY_SKILL_NAMES; do
    check_target "$skills_dir/$legacy_skill_name"
  done
  for legacy_command_name in $LEGACY_COMMAND_NAMES; do
    check_target "$commands_dir/$legacy_command_name"
  done
}

check_target_pair() {
  for left_component in $3; do
    for right_component in $4; do
      if [ "$1/$left_component" = "$2/$right_component" ]; then
        printf '%s\n' "USW target overlaps at $1/$left_component for $5 and $6; refusing to install." >&2
        exit 1
      fi
    done
  done
}

check_agent_pair() {
  check_target_pair "$1" "$3" "$SKILL_NAMES" "$SKILL_NAMES" "$5" "$6"
  check_target_pair "$1" "$4" "$SKILL_NAMES" "$COMMAND_NAMES" "$5" "$6"
  check_target_pair "$2" "$3" "$COMMAND_NAMES" "$SKILL_NAMES" "$5" "$6"
  check_target_pair "$2" "$4" "$COMMAND_NAMES" "$COMMAND_NAMES" "$5" "$6"
}

install_component() {
  base_dir="$1"
  component="$2"
  kind="$3"
  source_path="$ROOT_DIR/${kind}s/$component"
  target="$base_dir/$component"
  mkdir -p "$base_dir" || fail "$target" "cannot create parent"
  stage=$(mktemp -d "$base_dir/.usw-install.$component.XXXXXX") || fail "$target" "cannot create staging directory"
  if [ "$kind" = skill ]; then
    if ! cp -R "$source_path" "$stage/new" ||
       ! find "$stage/new" -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete ||
       ! find "$stage/new" -type d -name '__pycache__' -empty -delete; then
      rm -rf "$stage" || echo "Cleanup failed; remaining path: $stage" >&2
      fail "$target" "cannot prepare skill"
    fi
  elif ! cp "$source_path" "$stage/new"; then
    rm -rf "$stage" || echo "Cleanup failed; remaining path: $stage" >&2
    fail "$target" "cannot prepare command"
  fi
  had_target=0
  if [ -e "$target" ] || [ -L "$target" ]; then
    if ! mv "$target" "$stage/backup"; then
      rm -rf "$stage" || echo "Cleanup failed; remaining path: $stage" >&2
      fail "$target" "cannot move previous component to backup"
    fi
    had_target=1
  fi
  if ! mv "$stage/new" "$target"; then
    if [ "$had_target" -eq 1 ] && ! mv "$stage/backup" "$target"; then
      rm -rf "$stage/new" || echo "Cleanup failed; remaining path: $stage/new" >&2
      fail "$target" "cannot restore previous component; backup retained at $stage/backup"
    fi
    rm -rf "$stage" || echo "Cleanup failed; remaining path: $stage" >&2
    fail "$target" "cannot activate component"
  fi
  rm -rf "$stage" || fail "$target" "cleanup failed; remaining path: $stage"
  echo "Installed USW $kind at $target"
}

install_agent() {
  skills_dir="$1"
  commands_dir="$2"
  if [ "$FORCE" -eq 1 ]; then
    for legacy_skill_name in $LEGACY_SKILL_NAMES; do
      if [ -e "$skills_dir/$legacy_skill_name" ] || [ -L "$skills_dir/$legacy_skill_name" ]; then
        rm -rf "$skills_dir/$legacy_skill_name" || fail "$skills_dir/$legacy_skill_name" "cannot remove legacy skill"
      fi
    done
    for legacy_command_name in $LEGACY_COMMAND_NAMES; do
      if [ -e "$commands_dir/$legacy_command_name" ] || [ -L "$commands_dir/$legacy_command_name" ]; then
        rm -f "$commands_dir/$legacy_command_name" || fail "$commands_dir/$legacy_command_name" "cannot remove legacy command"
      fi
    done
  fi
  for skill_name in $SKILL_NAMES; do
    install_component "$skills_dir" "$skill_name" skill
  done
  for command_name in $COMMAND_NAMES; do
    install_component "$commands_dir" "$command_name" command
  done
}

case "$MODE" in all|qwen|codex|claude) ;; *) usage ;; esac
check_sources

if [ "$CHECK" -eq 1 ]; then
  exec python3 -I -S -B -X utf8 "$ROOT_DIR/dev/check_installation.py" "$ROOT_DIR" "$MODE" "$SKILL_NAMES" "$COMMAND_NAMES" \
    "$LEGACY_SKILL_NAMES" "$LEGACY_COMMAND_NAMES" "$QWEN_SKILLS_DIR" "$QWEN_COMMANDS_DIR" \
    "$CODEX_SKILLS_DIR" "$CODEX_COMMANDS_DIR" "$CLAUDE_SKILLS_DIR" "$CLAUDE_COMMANDS_DIR"
fi

if [ "$MODE" = all ] && [ "$FORCE" -eq 0 ]; then
  check_agent_pair "$QWEN_SKILLS_DIR" "$QWEN_COMMANDS_DIR" "$CODEX_SKILLS_DIR" "$CODEX_COMMANDS_DIR" qwen codex
  check_agent_pair "$QWEN_SKILLS_DIR" "$QWEN_COMMANDS_DIR" "$CLAUDE_SKILLS_DIR" "$CLAUDE_COMMANDS_DIR" qwen claude
  check_agent_pair "$CODEX_SKILLS_DIR" "$CODEX_COMMANDS_DIR" "$CLAUDE_SKILLS_DIR" "$CLAUDE_COMMANDS_DIR" codex claude
fi

check_install_path "$ROOT_DIR/skills" source
check_install_path "$ROOT_DIR/commands" source

case "$MODE" in
  all)
    check_agent_targets "$QWEN_SKILLS_DIR" "$QWEN_COMMANDS_DIR"
    check_agent_targets "$CODEX_SKILLS_DIR" "$CODEX_COMMANDS_DIR"
    check_agent_targets "$CLAUDE_SKILLS_DIR" "$CLAUDE_COMMANDS_DIR"
    install_agent "$QWEN_SKILLS_DIR" "$QWEN_COMMANDS_DIR"
    install_agent "$CODEX_SKILLS_DIR" "$CODEX_COMMANDS_DIR"
    install_agent "$CLAUDE_SKILLS_DIR" "$CLAUDE_COMMANDS_DIR"
    ;;
  qwen)
    check_agent_targets "$QWEN_SKILLS_DIR" "$QWEN_COMMANDS_DIR"
    install_agent "$QWEN_SKILLS_DIR" "$QWEN_COMMANDS_DIR"
    ;;
  codex)
    check_agent_targets "$CODEX_SKILLS_DIR" "$CODEX_COMMANDS_DIR"
    install_agent "$CODEX_SKILLS_DIR" "$CODEX_COMMANDS_DIR"
    ;;
  claude)
    check_agent_targets "$CLAUDE_SKILLS_DIR" "$CLAUDE_COMMANDS_DIR"
    install_agent "$CLAUDE_SKILLS_DIR" "$CLAUDE_COMMANDS_DIR"
    ;;
esac

echo "Start a new agent session to load the installed USW commands."
