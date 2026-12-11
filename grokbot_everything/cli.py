from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
PROMPTS = ROOT / "prompts"
API = os.environ.get("XAI_BASE_URL", "https://api.x.ai/v1").rstrip("/")
MODEL = os.environ.get("GROK_MODEL", "grok-4.7")
SWARM_MODEL = os.environ.get("GROK_SWARM_MODEL", "grok-4.20-multi-agent-latest")

ROLES = [
    ("scout", "Find promising directions and missing context. Prefer primary evidence."),
    ("skeptic", "Attack assumptions, find counterexamples, risks, and contradictions."),
    ("builder", "Turn the objective into a concrete implementable solution."),
    ("operator", "Reduce the plan to steps, dependencies, owners, and approval gates."),
    ("verifier", "Define what would prove or falsify each important claim."),
    ("economist", "Look for cost, leverage, opportunity cost, and unnecessary complexity."),
    ("user", "Judge whether the result is actually useful to a normal user."),
    ("editor", "Compress the result into the clearest possible final form."),
]


def _extract_text(payload: dict) -> str:
    if isinstance(payload.get("output_text"), str):
        return payload["output_text"].strip()
    out = []
    for item in payload.get("output", []) or []:
        for c in item.get("content", []) or []:
            if isinstance(c, dict) and c.get("type") in {"output_text", "text"}:
                text = c.get("text")
                if isinstance(text, str):
                    out.append(text)
    return "\n".join(out).strip() or json.dumps(payload, indent=2)


def call_xai(prompt: str, *, model: str = MODEL, tools: list[dict] | None = None) -> str:
    key = os.environ.get("XAI_API_KEY")
    if not key:
        raise RuntimeError("XAI_API_KEY is not set. Use --dry-run or paste a prompt into Grok Bot.")
    body = {"model": model, "input": prompt}
    if tools:
        body["tools"] = tools
    req = urllib.request.Request(
        f"{API}/responses",
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return _extract_text(json.load(r))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"xAI API error {e.code}: {detail}") from e


def mode_prompt(task: str, mode: str) -> tuple[str, list[dict]]:
    common = (
        "Be concrete. Separate facts from inference. Preserve uncertainty. "
        "Do not claim an external action happened unless you have evidence it happened.\n\n"
    )
    if mode == "research":
        return common + (
            "You are a research lead. Build an evidence map, not a generic summary. "
            "Search broadly, deduplicate repeated claims, prefer primary sources, "
            "and end with: FINDINGS / CONTRADICTIONS / SOURCES / NEXT ACTION.\n\nTASK:\n" + task
        ), [{"type": "web_search"}, {"type": "x_search"}]
    if mode == "build":
        return common + (
            "You are a builder with a separate verifier mindset. Produce the implementation, "
            "then explicitly list checks, failure cases, and what remains unverified.\n\nTASK:\n" + task
        ), [{"type": "code_interpreter"}]
    if mode == "chief":
        return common + (
            "You are an AI Chief of Staff. Turn the goal into jobs, parallelize what can be parallel, "
            "define evidence of done, and stop before external/expensive/irreversible actions. "
            "Return one short decision brief.\n\nGOAL:\n" + task
        ), []
    if mode == "operator":
        return common + (
            "You are an operator. Turn the request into an executable workflow: objective, inputs, ordered steps, "
            "parallel steps, tools, approval gates, evidence of done, recovery path, and one next action.\n\nREQUEST:\n" + task
        ), []
    return common + task, []


def cmd_doctor(_: argparse.Namespace) -> int:
    print("grokbot-everything doctor")
    print(f"python: {sys.version.split()[0]}")
    print(f"model:  {MODEL}")
    print(f"swarm:  {SWARM_MODEL}")
    print(f"api:    {API}")
    print(f"key:    {'set' if os.environ.get('XAI_API_KEY') else 'not set (prompt pack still works)'}")
    return 0


def cmd_prompt(args: argparse.Namespace) -> int:
    path = PROMPTS / f"{args.name}.md"
    if not path.exists():
        names = ", ".join(sorted(p.stem for p in PROMPTS.glob("*.md")))
        print(f"unknown prompt: {args.name}\navailable: {names}", file=sys.stderr)
        return 2
    print(path.read_text())
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    prompt, tools = mode_prompt(args.task, args.mode)
    if args.dry_run:
        print("MODEL:", MODEL)
        print("TOOLS:", json.dumps(tools))
        print("\nPROMPT:\n", prompt)
        return 0
    print(call_xai(prompt, tools=tools))
    return 0


def cmd_swarm(args: argparse.Namespace) -> int:
    n = max(2, min(args.agents, len(ROLES)))
    selected = ROLES[:n]
    if args.dry_run:
        print(f"model: {SWARM_MODEL}\nagents: {n}\n")
        for name, brief in selected:
            print(f"[{name}] {brief}")
        return 0

    def worker(role: tuple[str, str]) -> tuple[str, str]:
        name, brief = role
        p = (
            f"ROLE: {name}\nROLE BRIEF: {brief}\n\n"
            "Work independently. Do not assume the other agents agree with you. "
            "Return concise evidence, reasoning, risks, and a proposed answer.\n\n"
            f"OBJECTIVE:\n{args.task}"
        )
        return name, call_xai(p, model=SWARM_MODEL)

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=n) as ex:
        futures = [ex.submit(worker, role) for role in selected]
        for f in concurrent.futures.as_completed(futures):
            results.append(f.result())

    packet = "\n\n".join(f"## {name}\n{text}" for name, text in results)
    synth = (
        "You are the lead synthesizer. Merge these independent agent reports into one answer. "
        "Do not erase disagreements: surface them. Prefer claims with evidence. "
        "End with DECISION / EVIDENCE / RISKS / NEXT STEP.\n\n"
        f"ORIGINAL OBJECTIVE:\n{args.task}\n\nAGENT REPORTS:\n{packet}"
    )
    print(call_xai(synth, model=MODEL))
    return 0


def cmd_memory(args: argparse.Namespace) -> int:
    path = Path(args.file).expanduser()
    if args.action == "show":
        if not path.exists():
            print("(memory is empty)")
            return 0
        print(path.read_text(encoding="utf-8"))
        return 0
    if args.action == "add":
        path.parent.mkdir(parents=True, exist_ok=True)
        existing = path.read_text(encoding="utf-8") if path.exists() else "# Grokbot Working Memory\n\n"
        with path.open("w", encoding="utf-8") as f:
            f.write(existing.rstrip() + "\n- " + args.text.strip() + "\n")
        print(f"saved to {path}")
        return 0
    return 2


def main() -> int:
    p = argparse.ArgumentParser(prog="grokbot-everything")
    sub = p.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("doctor", help="show runtime configuration")
    d.set_defaults(func=cmd_doctor)

    pp = sub.add_parser("prompt", help="print a copy-paste prompt")
    pp.add_argument("name")
    pp.set_defaults(func=cmd_prompt)

    r = sub.add_parser("run", help="run one task through xAI Responses API")
    r.add_argument("task")
    r.add_argument("--mode", choices=["default", "research", "build", "chief", "operator"], default="default")
    r.add_argument("--dry-run", action="store_true")
    r.set_defaults(func=cmd_run)

    s = sub.add_parser("swarm", help="run specialized parallel roles and synthesize")
    s.add_argument("task")
    s.add_argument("--agents", type=int, default=5)
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(func=cmd_swarm)

    m = sub.add_parser("memory", help="keep a tiny local working-memory file")
    m.add_argument("action", choices=["show", "add"])
    m.add_argument("text", nargs="?", default="")
    m.add_argument("--file", default=".grokbot-memory.md")
    m.set_defaults(func=cmd_memory)

    args = p.parse_args()
    try:
        return int(args.func(args) or 0)
    except RuntimeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
