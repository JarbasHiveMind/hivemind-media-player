#!/usr/bin/env python3
"""Compare the README and docs pages with the source files. Standard library only."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", ROOT / "AGENTS.md", *sorted((ROOT / "docs").glob("*.md"))]
errors = []


def check(label, documented, source):
    print(f"compared {label}: {len(source)} in source, {len(documented)} in docs")
    if documented != source:
        errors.append(f"{label}: docs {documented!r} != source {source!r}")


def rows(page, header):
    """The cells of each row of the table whose header row starts with `header`."""
    lines = (ROOT / page).read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(f"| {header} |"))
    out = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        out.append([cell.strip() for cell in line.strip("|").split("|")])
    return out


def code(cell):
    return re.findall(r"`([^`]+)`", cell)


def calls(tree, attr):
    return [n for n in ast.walk(tree)
            if isinstance(n, ast.Call) and getattr(n.func, "attr", None) == attr]


project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
plugin = ast.parse((ROOT / "hivemind_player_protocol/__init__.py").read_text(encoding="utf-8"))
script = ast.parse((ROOT / "hivemind-player-ctl.py").read_text(encoding="utf-8"))
entry_points = project["entry-points"]["hivemind.agent.protocol"]
entry_point = next(iter(entry_points))

# config keys and defaults
keys = {c.args[0].value: json.dumps(c.args[1].value)
        for c in calls(plugin, "get")
        if getattr(c.func.value, "attr", None) == "config"}
check("config keys",
      {code(r[0])[0]: code(r[1])[0] for r in rows("docs/configuration.md", "Key")}, keys)

# bus events
events = sorted(c.args[0].value for c in calls(plugin, "on"))
check("bus events",
      sorted(code(r[0])[0] for r in rows("docs/architecture.md", "Event")), events)

# extras
extras = {"extras": sorted(re.split("[<>=!~]", r)[0] for r in project["optional-dependencies"]["extras"])}
check("extras",
      {code(r[0])[0]: sorted(code(r[1])) for r in rows("docs/configuration.md", "Extra")}, extras)

# commands of the control script and the message that each one sends
commands, options = {}, []
for func in (n for n in script.body if isinstance(n, ast.FunctionDef)):
    for deco in func.decorator_list:
        kind = getattr(getattr(deco, "func", None), "attr", None)
        if kind == "option":
            options.append(deco.args[0].value)
        if kind != "command":
            continue
        name = next((k.value.value for k in deco.keywords if k.arg == "name"), func.name)
        sent = [c.args[0].value for c in ast.walk(func)
                if isinstance(c, ast.Call) and getattr(c.func, "id", None) == "Message"]
        if any(isinstance(c, ast.Call) and getattr(c.func, "id", None) == "_get_play_message"
               for c in ast.walk(func)):
            sent.append("ovos.common_play.play")
        commands[name] = sent[0] if name != "interactive" else None
documented = {}
for r in rows("docs/control-script.md", "Command"):
    name = code(r[0])[0].split()[0]
    documented[name] = code(r[1])[0] if name != "interactive" else None
check("commands", documented, commands)
check("options", sorted(code(r[0])[0] for r in rows("docs/control-script.md", "Option")),
      sorted(options))
app = next(k.value.value for n in ast.walk(script) if isinstance(n, ast.Call)
           and getattr(n.func, "id", None) == "NodeIdentity" for k in n.keywords)

# permissions: each message type that the script sends or a page grants has a row
permissions = (ROOT / "docs/permissions.md").read_text(encoding="utf-8")
listed = set(re.findall(r"^\| `([^`]+)` \|", permissions, re.M))
granted = {m for p in PAGES for m in re.findall(r"--allow ([\w.:]+)", p.read_text(encoding="utf-8"))}
for page in PAGES:
    for line in re.findall(r"hivemind-core allow-msg (.+?)$", page.read_text(encoding="utf-8"), re.M):
        granted |= {w for w in line.split("`")[0].split() if "." in w or w == "speak"}
missing = sorted((set(filter(None, commands.values())) | granted) - listed)
check("message types without a row in permissions.md", missing, [])

# names used in the examples of every page
for page in PAGES:
    text = page.read_text(encoding="utf-8")
    name = page.relative_to(ROOT)
    for block in re.findall(r"```json\n(.*?)```", text, re.S):
        data = json.loads(block)
        if "agent_protocol" in data:
            agent = data["agent_protocol"]
            if agent["module"] != entry_point or entry_point not in agent:
                errors.append(f"{name}: agent_protocol does not use {entry_point}")
    for command in re.findall(r"^python hivemind-player-ctl\.py (.+)$", text, re.M):
        words = re.sub(r"--\w+ \S+", "", command).split()
        if words[0] not in commands:
            errors.append(f"{name}: unknown command {words[0]}")
    for used in re.findall(r"hivemind-client --app (\S+)", text):
        if used != app:
            errors.append(f"{name}: --app {used}, the script reads {app}")
    for extra in re.findall(r"hivemind-player-protocol\[([\w,]+)\]", text):
        for part in extra.split(","):
            if part not in project["optional-dependencies"]:
                errors.append(f"{name}: no extra {part}")

print(f"pages checked: {len(PAGES)}, differences: {len(errors)}")
for error in errors:
    print(error)
sys.exit(1 if errors else 0)
