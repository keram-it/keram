#!/usr/bin/env python3
"""Static checks for plugins/keram (ADR-0012 budgets, ADR-0013 capability map, ADR-0006 wording).

Run: python3 -I tools/lint-plugin.py   (stdlib only). Exit 1 on any error.
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PLUGIN = os.path.join(ROOT, "plugins", "keram")

ROUTER = {"make"}
HUBS = {"product", "delivery"}
ENTRIES = {"create-epic", "split-epic", "refine-epic", "create-issue", "develop", "review-pr", "address-pr-feedback", "init", "research", "build"}
COMMANDS = {"help"}
WORD_BUDGET = {"router": 400, "hub": 1500, "entry": 300, "command": 300, "skill": 1500}
ALWAYS_ON_BUDGET_TOKENS = 2000
# Wording that tries to override the user's settings or shouts instead of enforcing (ADR-0006).
COERCIVE = [
    (r"\bMUST\b", "all-caps MUST"),
    (r"(?i)no exceptions", "'no exceptions'"),
    (r"(?i)regardless of (the )?(user'?s? )?permission", "permission override"),
    (r"\bMANDATORY\b", "all-caps MANDATORY"),
    (r"(?i)use proactively", "'use PROACTIVELY'"),
]

errors, notes = [], []


def frontmatter(path):
    text = open(path).read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).splitlines():
        kv = re.match(r"^([a-z-]+):\s*(.*)$", line)
        if kv:
            meta[kv.group(1)] = kv.group(2).strip().strip('"')
    return meta, m.group(2)


def words(text):
    return len(re.findall(r"\S+", text))


def role(name):
    if name in ROUTER:
        return "router"
    if name in HUBS:
        return "hub"
    if name in ENTRIES:
        return "entry"
    if name in COMMANDS:
        return "command"
    return "skill"


def check_skills():
    always_on = 0
    skills_dir = os.path.join(PLUGIN, "skills")
    names = sorted(n for n in os.listdir(skills_dir) if os.path.isdir(os.path.join(skills_dir, n)))
    for name in names:
        path = os.path.join(skills_dir, name, "SKILL.md")
        if not os.path.isfile(path):
            errors.append(f"skills/{name}: no SKILL.md")
            continue
        meta, body = frontmatter(path)
        if meta.get("name") != name:
            errors.append(f"skills/{name}: frontmatter name is {meta.get('name')!r}")
        if not meta.get("description"):
            errors.append(f"skills/{name}: no description")
        r = role(name)
        n = words(open(path).read())
        if n > WORD_BUDGET[r]:
            errors.append(f"skills/{name}: {n} words, {r} budget {WORD_BUDGET[r]}")
        if r == "hub" and meta.get("disable-model-invocation") != "true":
            errors.append(f"skills/{name}: hubs are entered through workflows; set disable-model-invocation: true")
        if r == "hub" and re.search(r"\$\{CLAUDE_(SKILL_DIR|PLUGIN_ROOT)\}", body):
            errors.append(f"skills/{name}: a hub is read, never invoked, so ${{CLAUDE_*}} is never substituted in it; "
                          "let the entry skill pass absolute paths")
        if r == "entry" and not re.search(r"`H` is `\$\{CLAUDE_SKILL_DIR\}(/\.\./[a-z-]+)?`", body):
            errors.append(f"skills/{name}: entry skills must tell the hub what `H` and `P` are (absolute paths)")
        if r == "command" and meta.get("disable-model-invocation") != "true":
            errors.append(f"skills/{name}: commands are slash-only; set disable-model-invocation: true")
        if r == "router" and meta.get("disable-model-invocation") != "true":
            errors.append(f"skills/{name}: the router is slash-only; set disable-model-invocation: true")
        if not os.path.isfile(os.path.join(skills_dir, name, "card.yaml")):
            errors.append(f"skills/{name}: no card.yaml")
        if meta.get("disable-model-invocation") != "true":
            always_on += len(meta.get("description", "")) // 4 + 10
        notes.append(f"skills/{name}: {n} words ({r})")
    return names, always_on


def check_agents():
    tokens = 0
    adir = os.path.join(PLUGIN, "agents")
    names = []
    if os.path.isdir(adir):
        for f in sorted(os.listdir(adir)):
            if not f.endswith(".md"):
                continue
            meta, _ = frontmatter(os.path.join(adir, f))
            names.append(meta.get("name", f[:-3]))
            if not meta.get("tools"):
                errors.append(f"agents/{f}: no tools: allowlist")
            tokens += len(meta.get("description", "")) // 4 + 10
    return names, tokens


def check_wording():
    for sub in ("skills", "agents", "policies", "core"):
        base = os.path.join(PLUGIN, sub)
        for dirpath, _, files in os.walk(base):
            for f in files:
                if not f.endswith(".md"):
                    continue
                path = os.path.join(dirpath, f)
                for i, line in enumerate(open(path), 1):
                    for pat, label in COERCIVE:
                        if re.search(pat, line):
                            errors.append(f"{os.path.relpath(path, PLUGIN)}:{i}: coercive wording ({label})")


def check_capabilities(skill_names, agent_names):
    path = os.path.join(PLUGIN, "adapters", "capabilities.yaml")
    market = json.load(open(os.path.join(ROOT, ".claude-plugin", "marketplace.json")))
    ecc = next((p for p in market["plugins"] if p["name"] == "keram-ecc-agents"), {})
    ecc_agents = {os.path.basename(a)[:-3] for a in ecc.get("agents", [])}
    caps, cap = {}, None
    for line in open(path):
        m = re.match(r"^([a-z][a-z0-9-]*):\s*$", line)
        if m:
            cap = m.group(1)
            caps[cap] = {"providers": [], "planned": False}
        elif cap and re.match(r"^\s+status:\s*planned", line):
            caps[cap]["planned"] = True
        elif cap and (pm := re.match(r"^\s+providers:\s*\[(.*)\]", line)):
            caps[cap]["providers"] = [x.strip() for x in pm.group(1).split(",") if x.strip()]
    used_ecc = set()
    for cap, c in caps.items():
        if not c["providers"]:
            errors.append(f"capabilities.yaml {cap}: no providers")
        for prov in c["providers"]:
            kind, _, name = prov.partition(":")
            if kind == "ecc-agent":
                used_ecc.add(name)
                if name not in ecc_agents:
                    errors.append(f"capabilities.yaml {cap}: {prov} isn't listed in the keram-ecc-agents marketplace entry")
            elif kind == "keram" and name not in skill_names:
                errors.append(f"capabilities.yaml {cap}: {prov} doesn't exist")
            elif kind == "keram-agent" and name not in agent_names and not c["planned"]:
                errors.append(f"capabilities.yaml {cap}: {prov} doesn't exist and isn't marked planned")
            elif kind not in ("builtin", "builtin-agent", "keram", "keram-agent", "ecc-agent"):
                errors.append(f"capabilities.yaml {cap}: unknown provider kind in {prov}")
    for name in sorted(ecc_agents - used_ecc):
        errors.append(f"marketplace keram-ecc-agents lists {name}, but no capability uses it")
    for p in market["plugins"]:
        if p["name"] == "keram-ecc-agents":
            src = p.get("source", {})
            if not re.fullmatch(r"[0-9a-f]{40}", src.get("sha", "")):
                errors.append("keram-ecc-agents: source must be pinned to a full 40-character sha")
            if src.get("sha", "")[:7] not in p.get("version", ""):
                errors.append("keram-ecc-agents: version must carry the pinned sha as build metadata")
    if "keram-ecc-agents" not in next(p for p in market["plugins"] if p["name"] == "keram").get("dependencies", []):
        errors.append("marketplace: keram must declare keram-ecc-agents as a dependency")
    pj = json.load(open(os.path.join(PLUGIN, ".claude-plugin", "plugin.json")))
    if pj.get("dependencies"):
        errors.append("plugin.json: declare dependencies on the marketplace entry; in plugin.json they stop --plugin-dir and eval runs from loading (ADR-0013)")


def check_router_matches_gates():
    gates = json.load(open(os.path.join(PLUGIN, "gates.json")))
    router = open(os.path.join(PLUGIN, "skills", "make", "SKILL.md")).read()
    routed = set(re.findall(r"\|\s*`([a-z-]+)`\s*\|", router))
    workflows = {w for w, d in gates["workflows"].items() if not d.get("slash_only")}
    for w, d in gates["workflows"].items():
        if d.get("slash_only"):
            meta, _ = frontmatter(os.path.join(PLUGIN, "skills", w, "SKILL.md"))
            if meta.get("disable-model-invocation") != "true":
                errors.append(f"gates.json marks {w} slash_only, but its skill is model-invocable")
    if routed != workflows:
        errors.append(f"router table and gates.json disagree: router-only {sorted(routed - workflows)}, gates-only {sorted(workflows - routed)}")
    for w, d in gates["workflows"].items():
        if d.get("slash_only") and f"/keram:{w}" not in router:
            errors.append(f"router doesn't name the manual command /keram:{w}")
    if set(gates["workflows"]) != ENTRIES:
        errors.append(f"gates.json workflows differ from the lint's ENTRIES: {sorted(set(gates['workflows']) ^ ENTRIES)}")


def check_path_references():
    """`H/<path>` (the citing skill's own directory) and `P/<path>` (plugin root) cited in plugin markdown
    must exist. `H` outside a skill is an error."""
    for sub in ("skills", "policies", "agents", "adapters"):
        for dirpath, _, files in os.walk(os.path.join(PLUGIN, sub)):
            for f in files:
                if not f.endswith(".md"):
                    continue
                path = os.path.join(dirpath, f)
                for i, line in enumerate(open(path), 1):
                    for base, rel in re.findall(r"`(H|P)/([A-Za-z0-9_./-]+?)/?(?:#[^`]*)?`", line):
                        parts = os.path.relpath(path, PLUGIN).split(os.sep)
                        if base == "H" and parts[0] != "skills":
                            errors.append(f"{os.path.relpath(path, PLUGIN)}:{i}: H/ is only meaningful inside a skill")
                            continue
                        hub = os.path.join(PLUGIN, "skills", parts[1]) if parts[0] == "skills" else PLUGIN
                        target = os.path.join(hub if base == "H" else PLUGIN, rel)
                        if not os.path.exists(target):
                            errors.append(f"{os.path.relpath(path, PLUGIN)}:{i}: cites {base}/{rel}, which doesn't exist")


def check_eval_graders():
    """Catch grader frontmatter the eval tool rejects at load time (it then skips the whole case)."""
    evals = os.path.join(PLUGIN, "evals")
    for case in sorted(os.listdir(evals)):
        gdir = os.path.join(evals, case, "graders")
        if not os.path.isdir(gdir):
            continue
        for f in sorted(os.listdir(gdir)):
            meta, _ = frontmatter(os.path.join(gdir, f))
            if meta.get("arm") not in (None, "both", "with-only"):
                errors.append(f"evals/{case}/graders/{f}: arm must be both or with-only, not {meta['arm']!r}")
            if meta.get("type") not in ("regex", "tool_used", "llm", "file_exists", "tool_order"):
                errors.append(f"evals/{case}/graders/{f}: unknown grader type {meta.get('type')!r}")


def main():
    skill_names, skill_tokens = check_skills()
    agent_names, agent_tokens = check_agents()
    check_wording()
    check_capabilities(skill_names, agent_names)
    check_router_matches_gates()
    check_path_references()
    check_eval_graders()
    core_tokens = len(open(os.path.join(PLUGIN, "core", "AGENTS.md")).read()) // 4
    market = json.load(open(os.path.join(ROOT, ".claude-plugin", "marketplace.json")))
    ecc_tokens = 70 * sum(len(p.get("agents", [])) + len(p.get("skills", []))
                          for p in market["plugins"] if p["name"].startswith("keram-ecc"))
    total = core_tokens + skill_tokens + agent_tokens + ecc_tokens
    notes.append(f"always-on estimate: ~{total} tokens (constitution {core_tokens}, skills {skill_tokens}, "
                 f"agents {agent_tokens}, keram-ecc ~{ecc_tokens})")
    if total > ALWAYS_ON_BUDGET_TOKENS:
        errors.append(f"always-on estimate ~{total} tokens exceeds {ALWAYS_ON_BUDGET_TOKENS}")
    for n in notes:
        print(n)
    for e in errors:
        print(f"ERROR {e}", file=sys.stderr)
    print("lint: " + ("ok" if not errors else f"{len(errors)} error(s)"))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
