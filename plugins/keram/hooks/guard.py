"""keram command guard (Claude Code PreToolUse hook for Bash).

Reads the hook JSON on stdin, splits the shell command into simple commands
(through ;, &&, ||, |, subshells, $(...), backticks, `sh -c` and `eval`),
and checks each one against the rules below. Decisions come from policy.json:
"deny", "ask" or "off". The strictest decision across all matches wins.

This is a seatbelt, not a sandbox: a script written to disk and then run,
an alias, or encoded payloads are out of reach. See README "Guard limits".

Override per rule with KERAM_GUARD_OFF_RULES=rule-a,rule-b.
"""

import json
import os
import re
import shlex
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "fish"}
WRAPPERS = {"sudo", "doas", "env", "command", "builtin", "exec", "nohup", "time", "nice", "timeout", "xargs", "caffeinate"}
CONTROL = {";", "&", "&&", "||", "|", "|&", "(", ")", ";;", "\n"}
KEYWORDS = {"do", "then", "else", "elif", "if", "while", "until", "!", "{", "}"}
CATASTROPHIC = {"/", "/*", "~", "~/", "~/*", "$HOME", "$HOME/", "$HOME/*", "${HOME}", "${HOME}/", "${HOME}/*",
                "/Users", "/home", "/System", "/usr", "/etc", "/var", "/opt", "/bin", "/Library", "/Applications"}
RANK = {"off": 0, "ask": 1, "deny": 2}


def load_policy():
    with open(os.path.join(HERE, "policy.json")) as f:
        policy = json.load(f)
    off = {r.strip() for r in os.environ.get("KERAM_GUARD_OFF_RULES", "").split(",") if r.strip()}
    for rule in off:
        policy["rules"][rule] = "off"
    return policy


HEREDOC = re.compile(r"(?<!<)<<(-?)\s*(['\"]?)([A-Za-z_][\w.-]*)\2")
SHELL_HEREDOC = re.compile(r"(^|[;&|(]\s*)(\S*/)?(sh|bash|zsh|dash|ksh)\b[^<;&|]*<<")


def strip_heredocs(command):
    """Drop heredoc bodies (file contents, scripts for other interpreters), keeping the ones fed to a shell."""
    out, pending = [], []
    for line in command.split("\n"):
        if pending:
            tab, word, keep = pending[0]
            if (line.lstrip("\t") if tab else line) == word:
                pending.pop(0)
            elif keep:
                out.append(line)
            continue
        out.append(line)
        keep = bool(SHELL_HEREDOC.search(line))
        pending = [(bool(m.group(1)), m.group(3), keep) for m in HEREDOC.finditer(line)]
    return "\n".join(out)


def split_commands(command):
    """Yield token lists, one per simple command, recursing into nested shells.
    A subshell's start and end are yielded as the markers "(" and ")"."""
    text = strip_heredocs(command)
    text = text.replace("$(", " ; ( ").replace("`", " ; ").replace("\n", " ; ")
    lex = shlex.shlex(text, posix=True, punctuation_chars=";&|()<>")
    lex.whitespace_split = True
    lex.commenters = ""
    try:
        tokens = list(lex)
    except ValueError:  # unbalanced quotes: fall back to a plain split
        tokens = text.split()
    current, skip_next = [], False
    for tok in tokens:
        if skip_next:  # target of a redirection, e.g. `> /dev/null`
            skip_next = False
            continue
        if set(tok) <= set(";&|()<>") and ("<" in tok or ">" in tok):
            skip_next = True
            continue
        if tok in CONTROL or set(tok) <= set(";&|()"):
            if current:
                yield current
            current = []
            for ch in tok:
                if ch in "()":
                    yield ch
            if tok in ("|", "|&"):
                current = ["<pipe>"]
        else:
            current.append(tok)
    if current:
        yield current


def unwrap(tokens):
    """Strip env assignments and wrapper commands; return (piped, argv)."""
    piped = bool(tokens) and tokens[0] == "<pipe>"
    argv = tokens[1:] if piped else list(tokens)
    while argv:
        head = os.path.basename(argv[0].lstrip("\\"))
        if argv[0] in KEYWORDS or ("=" in argv[0] and not argv[0].startswith("-") and argv[0].split("=", 1)[0].isidentifier()):
            argv = argv[1:]
        elif head in WRAPPERS:
            argv = argv[1:]
            # drop the wrapper's own options and arguments (e.g. `timeout 5`, `nice -n 10`, `sudo -u x`)
            while argv and (argv[0].startswith("-") or argv[0][:1].isdigit() or
                            ("=" in argv[0] and argv[0].split("=", 1)[0].isidentifier())):
                takes_value = argv[0] in ("-u", "-g", "-n", "-I", "-L", "-P", "-s")
                argv = argv[2:] if takes_value else argv[1:]
        else:
            break
    if argv:
        argv[0] = os.path.basename(argv[0].lstrip("\\"))
    return piped, argv


def short_flags(arg, value_flags=""):
    """Characters of a short-option cluster like -fr; stops at a flag that takes a value."""
    if not arg.startswith("-") or arg.startswith("--") or len(arg) < 2:
        return set()
    out = set()
    for ch in arg[1:]:
        out.add(ch)
        if ch in value_flags:
            break
    return out


def current_branch(cwd):
    try:
        out = subprocess.run(["git", "-C", cwd or ".", "symbolic-ref", "--short", "HEAD"],
                             capture_output=True, text=True, timeout=3)
        return out.stdout.strip() if out.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def project_root(cwd):
    """The git worktree containing cwd, or cwd itself outside git."""
    try:
        out = subprocess.run(["git", "-C", cwd, "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, timeout=3)
        if out.returncode == 0 and out.stdout.strip():
            return os.path.realpath(out.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        pass
    return os.path.realpath(cwd)


def temp_roots():
    roots = ["/tmp", "/private/tmp"]
    roots += [os.environ[v] for v in ("TMPDIR",) if os.environ.get(v)]
    if os.environ.get("CLAUDE_JOB_DIR"):
        roots.append(os.path.join(os.environ["CLAUDE_JOB_DIR"], "tmp"))
    return {os.path.realpath(r) for r in roots}


VAR = re.compile(r"\$(?:\{(\w+)\}|(\w+))")


def expand_partial(word, cwd, shell_vars):
    """Expand ~ and the $VARS known from earlier assignments or the environment; leave the rest."""
    if word == "~" or word.startswith("~/"):
        word = os.path.expanduser("~") + word[1:]
    known = {**os.environ, **shell_vars}
    if cwd:
        known["PWD"] = cwd
    return VAR.sub(lambda m: known.get(m.group(1) or m.group(2), m.group(0)), word)


def expand(word, cwd, shell_vars):
    """Fully expanded word, or None if any $VAR stays unknown."""
    word = expand_partial(word, cwd, shell_vars)
    return None if "$" in word else word


def catastrophic_paths():
    plain = [p for p in CATASTROPHIC if "$" not in p and "*" not in p and not p.startswith("~")]
    return {os.path.realpath(p) for p in plain} | {os.path.realpath(os.path.expanduser("~"))}


def inside(path, root):
    return path.startswith(root + os.sep)


def is_outside(target, cwd, shell_vars):
    """True if target is (or contains) the working directory or the project root, or lies outside
    the project. Temp directories (/tmp, $TMPDIR, scratchpads) count as inside."""
    if target in ("*", "./*", ".*"):
        return True
    word = expand_partial(target, cwd, shell_vars)
    if "$" in word:
        # `/tmp/x-$c` with $c unknown: fine only when everything before $c already lies inside a temp dir
        head = os.path.dirname(word.split("$", 1)[0])
        if not head or not os.path.isabs(head):
            return True
        head = os.path.realpath(head)
        return not any(head == r or inside(head, r) for r in temp_roots())
    if not cwd and not os.path.isabs(word):
        return True
    path = os.path.realpath(os.path.join(cwd or "/", word))
    here, root = (os.path.realpath(cwd), project_root(cwd)) if cwd else (None, None)
    if path in (here, root):
        return True
    if any(inside(path, r) for r in temp_roots()):
        return False
    return not root or not inside(path, root)


def check_rm(args, cwd, shell_vars):
    flags, targets, end = set(), [], False
    for a in args:
        if not end and a == "--":
            end = True
        elif not end and a.startswith("--"):
            flags.add({"--recursive": "r", "--force": "f"}.get(a, a))
        elif not end and a.startswith("-") and len(a) > 1:
            flags |= short_flags(a)
        else:
            targets.append(a)
    if not ({"r", "R"} & flags):
        return []
    if not targets:  # e.g. `xargs rm -rf`: targets come from stdin and can't be checked
        return [("rm-recursive-outside", "recursive delete of targets the guard can't see")]
    hits = []
    expanded = [expand(t, cwd, shell_vars) for t in targets]
    if any(t.rstrip("/") in CATASTROPHIC or t in CATASTROPHIC for t in targets) or \
            any(e and os.path.realpath(os.path.join(cwd or "/", e)) in catastrophic_paths() for e in expanded):
        hits.append(("rm-catastrophic", "recursive delete of a system or home directory"))
    elif any(is_outside(t, cwd, shell_vars) for t in targets):
        hits.append(("rm-recursive-outside", "recursive delete outside the working directory, or of all of it"))
    return hits


def check_git(args, cwd, protected):
    rest = list(args)
    hits = []
    # global options before the subcommand
    while rest and rest[0].startswith("-"):
        opt = rest.pop(0)
        if opt in ("-C", "-c", "--git-dir", "--work-tree", "--namespace") and rest:
            val = rest.pop(0)
            if opt == "-c" and val.lower().startswith("core.hookspath"):
                hits.append(("git-no-verify", "overrides core.hooksPath, which skips git hooks"))
            if opt == "-C":
                cwd = os.path.join(cwd or "", val)
        elif opt.lower().startswith("-ccore.hookspath"):
            hits.append(("git-no-verify", "overrides core.hooksPath, which skips git hooks"))
    if not rest:
        return hits
    sub, opts = rest[0], rest[1:]
    if "--no-verify" in opts:
        hits.append(("git-no-verify", f"`git {sub} --no-verify` skips git hooks"))
    if sub == "commit" and any("n" in short_flags(o, "mFCctS") for o in opts):
        hits.append(("git-no-verify", "`git commit -n` skips git hooks"))
    if sub == "push":
        hits += check_push(opts, cwd, protected)
    elif sub == "reset" and "--hard" in opts:
        hits.append(("git-discard-changes", "`git reset --hard` discards uncommitted changes"))
    elif sub == "checkout" and ("--" in opts or "." in opts or "-f" in opts or "--force" in opts):
        hits.append(("git-discard-changes", "`git checkout` over paths discards uncommitted changes"))
    elif sub == "switch" and ({"-f", "--force", "--discard-changes"} & set(opts)):
        hits.append(("git-discard-changes", "`git switch --discard-changes` discards uncommitted changes"))
    elif sub == "restore":
        staged_only = ({"--staged", "-S"} & set(opts)) and not ({"--worktree", "-W"} & set(opts))
        if not staged_only and not restores_named_files(opts, cwd):
            hits.append(("git-discard-changes", "`git restore` of a directory or pattern discards uncommitted changes"))
    elif sub == "clean":
        dry = "--dry-run" in opts or any("n" in short_flags(o, "e") for o in opts)
        if not dry:
            hits.append(("git-discard-changes", "`git clean` deletes untracked files"))
    elif sub == "stash" and opts and opts[0] in ("drop", "clear"):
        hits.append(("git-discard-changes", f"`git stash {opts[0]}` deletes stashed changes"))
    elif sub == "branch":
        flags = set().union(*[short_flags(o) for o in opts]) if opts else set()
        long_ = set(opts)
        if "D" in flags or (({"d"} & flags or "--delete" in long_) and ({"f"} & flags or "--force" in long_)):
            hits.append(("git-branch-force-delete", "force-deletes a branch with unmerged commits"))
    return hits


def restores_named_files(opts, cwd):
    """True when `git restore` names only individual files: a deliberate, narrow undo.
    `.`, directories, globs, pathspec magic and --pathspec-from-file still ask."""
    paths, i = [], 0
    while i < len(opts):
        o = opts[i]
        if o in ("-s", "--source"):
            i += 2
            continue
        if o.startswith("--pathspec-from-file"):
            return False
        if o == "--" or o.startswith("-"):
            i += 1
            continue
        paths.append(o)
        i += 1
    if not paths or not cwd:
        return False
    for p in paths:
        if p.startswith(":") or any(c in p for c in "*?[") or "$" in p or p.endswith("/"):
            return False
        full = os.path.join(cwd, p)
        if os.path.isdir(full) or os.path.realpath(full) == os.path.realpath(cwd):
            return False
    return True


def check_push(opts, cwd, protected):
    force = delete = push_all = False
    positional = []
    for o in opts:
        if o in ("--force",) or o.startswith("--force-with-lease") or o == "--force-if-includes":
            force = True
        elif o == "--mirror":  # force-updates and prunes every ref on the remote
            force = push_all = True
        elif o in ("--delete",):
            delete = True
        elif o in ("--all", "--branches"):
            push_all = True
        elif o.startswith("--"):
            continue
        elif o.startswith("-"):
            flags = short_flags(o, "o")
            force |= "f" in flags
            delete |= "d" in flags
        else:
            positional.append(o)
    refspecs = positional[1:]
    hits = []

    def dest(ref):
        ref = ref.lstrip("+")
        dst = ref.split(":", 1)[1] if ":" in ref else ref
        if dst == "HEAD":
            dst = current_branch(cwd) or "HEAD"
        return dst.removeprefix("refs/heads/")

    for ref in refspecs:
        if ref.startswith(":") or delete:
            if dest(ref) in protected:
                hits.append(("git-delete-protected", f"deletes protected branch `{dest(ref)}` on the remote"))
        if ref.startswith("+"):
            force = True
    if force:
        targets = [dest(r) for r in refspecs if not r.startswith(":")]
        if not targets and not push_all:
            targets = [current_branch(cwd) or "?"]
        if push_all or any(t in protected for t in targets):
            hits.append(("git-push-force-protected", f"force-push to protected branch ({', '.join(targets) or 'all'})"))
        else:
            hits.append(("git-push-force", f"force-push to {', '.join(targets)} rewrites remote history"))
    return hits


GH_WRITE = {
    "pr": {"comment", "review", "merge", "create", "edit", "close", "reopen", "ready", "lock", "unlock", "update-branch"},
    "issue": {"comment", "create", "edit", "close", "reopen", "delete", "transfer", "lock", "unlock", "pin", "unpin"},
    "release": {"create", "delete", "edit", "upload", "delete-asset"},
    "repo": {"create", "delete", "edit", "rename", "archive", "unarchive", "fork", "sync", "deploy-key"},
    "workflow": {"run", "enable", "disable"},
    "run": {"cancel", "rerun", "delete"},
    "secret": {"set", "delete"},
    "variable": {"set", "delete"},
    "label": {"create", "edit", "delete", "clone"},
    "gist": {"create", "edit", "delete", "rename"},
    "cache": {"delete"},
    "ruleset": {"create", "edit", "delete"},
}
GH_RULE = {"pr": "gh-pr-write", "issue": "gh-issue-write"}
# gh flags that take a value, so the value isn't mistaken for a subcommand or endpoint
GH_VALUE_FLAGS = {"-R", "--repo", "-H", "--header", "-X", "--method", "-q", "--jq", "-t", "--template",
                  "-f", "-F", "--field", "--raw-field", "--input", "-p", "--preview", "--hostname",
                  "-b", "--body", "-F", "--body-file", "-B", "--base", "--head", "-T", "--title", "-l", "--label",
                  "-a", "--assignee", "-m", "--milestone", "-r", "--reviewer", "--cache", "-w", "--web"}
GH_VALUE_FLAGS -= {"-w", "--web"}  # boolean
GH_API_FIELDS = {"-f", "-F", "--field", "--raw-field", "--input"}


def gh_positionals(args):
    words, i = [], 0
    while i < len(args):
        a = args[i]
        if a in GH_VALUE_FLAGS:
            i += 2
            continue
        if not a.startswith("-"):
            words.append(a)
        i += 1
    return words


def check_gh(args):
    """Outward GitHub writes: comments, reviews, merges, issue and repo changes, mutating API calls."""
    words = gh_positionals(args)
    if not words:
        return []
    group = words[0]
    if group in GH_WRITE and len(words) > 1 and words[1] in GH_WRITE[group]:
        return [(GH_RULE.get(group, "gh-repo-write"), f"`gh {group} {words[1]}` writes to GitHub where others see it")]
    if group == "api":
        method = None
        for i, a in enumerate(args):
            if a in ("-X", "--method") and i + 1 < len(args):
                method = args[i + 1].upper()
            elif a.startswith("--method="):
                method = a.split("=", 1)[1].upper()
            elif a.startswith("-X") and len(a) > 2:
                method = a[2:].upper()
        has_fields = any(a in GH_API_FIELDS or a.startswith(("--field=", "--raw-field=", "--input=")) for a in args)
        endpoint = words[1] if len(words) > 1 else ""
        if endpoint == "graphql":
            if any("mutation" in a for a in args):
                return [("gh-api-write", "a GraphQL mutation writes to GitHub")]
            if any(a.startswith("--input") for a in args) or any(re.search(r"(^|=)@", a) for a in args):
                return [("gh-api-write", "a GraphQL query read from a file can't be checked for mutations")]
            return []
        if method in ("POST", "PATCH", "PUT", "DELETE") or (method is None and has_fields):
            return [("gh-api-write", f"`gh api` {method or 'POST (fields given)'} writes to GitHub")]
    return []


def is_assignment(tok):
    return "=" in tok and not tok.startswith("-") and tok.split("=", 1)[0].isidentifier()


def track_state(tokens, state):
    """Follow `cd DIR` and `NAME=value` / `export NAME=value` so later commands resolve paths."""
    words = tokens[1:] if tokens and tokens[0] == "<pipe>" else tokens
    while words and words[0] in KEYWORDS | {"export", "local", "readonly"}:
        words = words[1:]
    if words and all(is_assignment(w) for w in words):
        for w in words:
            name, value = w.split("=", 1)
            # may keep unknown $VARS, e.g. `t=/tmp/scaf-$c` in a loop
            state["vars"][name] = expand_partial(value, state["cwd"], state["vars"])
    elif words and words[0] == "cd":
        args = [a for a in words[1:] if not a.startswith("-")]
        target = expand(args[0], state["cwd"], state["vars"]) if args else os.path.expanduser("~")
        if target is None or (not os.path.isabs(target) and not state["cwd"]):
            state["cwd"] = None
        else:
            state["cwd"] = os.path.realpath(os.path.join(state["cwd"] or "/", target))


def check_simple(tokens, state, protected, depth=0):
    cwd, shell_vars = state["cwd"], state["vars"]
    piped, argv = unwrap(tokens)
    if not argv:
        return []
    cmd, args = argv[0], argv[1:]
    if cmd in SHELLS:
        if "-c" in args:
            i = args.index("-c")
            return analyze(args[i + 1], cwd, protected, depth + 1) if i + 1 < len(args) else []
        if piped and not [a for a in args if not a.startswith("-")]:
            return [("pipe-to-shell", "pipes text into a shell, so the guard can't see what runs")]
        return []
    if cmd == "eval":
        return analyze(" ".join(args), cwd, protected, depth + 1)
    if cmd == "rm":
        return check_rm(args, cwd, shell_vars)
    if cmd == "git":
        return check_git(args, cwd, protected)
    if cmd == "gh":
        return check_gh(args)
    if cmd == "find" and ("-delete" in args or any(a in ("-exec", "-execdir", "-ok") and i + 1 < len(args)
                                                    and os.path.basename(args[i + 1]) == "rm"
                                                    for i, a in enumerate(args))):
        return [("find-delete", "`find` deletes the files it matches")]
    if cmd.startswith("mkfs") or (cmd == "dd" and any(a.startswith("of=/dev/") for a in args)) or \
            (cmd == "diskutil" and args and args[0].lower().startswith(("erase", "zerodisk", "randomdisk"))):
        return [("disk-destroy", "overwrites a disk or partition")]
    return []


def analyze(command, cwd, protected, depth=0):
    if depth > 5:
        return [("pipe-to-shell", "shell nesting too deep to check")]
    hits, state, saved = [], {"cwd": cwd, "vars": {}}, []
    for tokens in split_commands(command):
        if tokens == "(":  # a subshell's cd and assignments end with it
            saved.append({"cwd": state["cwd"], "vars": dict(state["vars"])})
        elif tokens == ")":
            if saved:
                state = saved.pop()
        else:
            hits += check_simple(tokens, state, protected, depth)
            track_state(tokens, state)
    return hits


def decide(command, cwd, policy):
    hits = analyze(command, cwd, set(policy.get("protected_branches", [])))
    rules = policy["rules"]
    active = [(rid, why, rules.get(rid, "ask")) for rid, why in hits if rules.get(rid, "ask") != "off"]
    if not active:
        return None, []
    decision = max((d for _, _, d in active), key=RANK.get)
    return decision, active


def main():
    data = json.load(sys.stdin)
    if data.get("tool_name") not in (None, "Bash"):
        return
    command = (data.get("tool_input") or {}).get("command") or ""
    decision, active = decide(command, data.get("cwd"), load_policy())
    if not decision:
        return
    reasons = "; ".join(f"{why} [{rid}]" for rid, why, _ in active)
    hint = ("If this is intended, the user can run it themselves with the `!` prefix, "
            "or turn the rule off with KERAM_GUARD_OFF_RULES.") if decision == "deny" else ""
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,
        "permissionDecisionReason": f"keram guard: {reasons}. {hint}".strip(),
    }}))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # fail visible, not open
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": f"keram guard error ({type(exc).__name__}: {exc}); please confirm this command manually.",
        }}))
