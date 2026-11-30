set shell := ["bash", "-eu", "-c"]
set positional-arguments
set working-directory := "../.."

# 列出本仓 worktree 命令，并提示单个命令的帮助怎么查看
[default]
[private]
default:
    @python3 -B just/list_recipes.py wt

[doc("""
在 GODOT_WORKTREE_DIR 下创建并初始化关联 worktree，默认放在主检出旁。
Usage: <name> [branch]
  <name>      worktree 目录名。
  [branch]    分支名，默认使用 <name>。
  -h, --help  显示用法。
""")]
add NAME BRANCH="":
    #!/usr/bin/env bash
    set -eu
    case "$1" in -h|--help) exec just help wt add ;; esac
    target="$(just wt path "$1")"
    branch="${2:-$1}"
    git check-ref-format --branch "$branch" >/dev/null
    if git show-ref --verify --quiet "refs/heads/$branch"; then
        git worktree add -- "$target" "$branch"
    else
        git worktree add -b "$branch" -- "$target" HEAD
    fi
    cd "$target"
    if just init; then
        exit 0
    else
        result=$?
        printf 'worktree 已创建。请进入 %s 后重试 just init。\n' "$target" >&2
        exit "$result"
    fi

# 列出本仓 Git 注册的 worktree。
list:
    @git worktree list

[doc("""
输出指定名称对应的 worktree 绝对路径。
Usage: <name>
  <name>  worktree 目录名。
""")]
path NAME:
    @python3 -B scripts/worktree.py path "$1"

[doc("""
移除干净的 worktree。
Usage: <name>
  <name>      worktree 目录名。
  -h, --help  显示用法。
""")]
remove NAME:
    @case "$1" in \
      -h|--help) just help wt remove ;; \
      *) python3 -B scripts/worktree.py remove "$1" ;; \
    esac

[doc("""
在指定 worktree 中以无窗口模式运行 gdUnit4。
Usage: <name> [ARGV]...
  <name>      worktree 目录名。
  [ARGV]...   零个或多个参数，按原顺序传给指定 worktree 的 just check unit。
  -h, --help  显示用法。
""")]
test NAME *ARGS:
    @case "$1" in \
      -h|--help) just help wt test ;; \
      *) python3 -B scripts/worktree.py test "$@" ;; \
    esac
