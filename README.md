<p align="center">
  <img src="assets/hero.svg" alt="grokbot-everything" width="100%" />
</p>

<h1 align="center">grokbot-everything</h1>

<p align="center"><b>One Grok stack for research, coding, web, X, memory, multi-agent work and recurring ops.</b></p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%2B-111111?style=flat-square" />
  <img alt="License" src="https://img.shields.io/badge/license-MIT-111111?style=flat-square" />
  <img alt="Zero deps" src="https://img.shields.io/badge/runtime_deps-0-111111?style=flat-square" />
  <img alt="Unofficial" src="https://img.shields.io/badge/unofficial-community_toolkit-7c3aed?style=flat-square" />
</p>

> Stop using Grok as a chat box. Give it roles, tools, memory, approval rules and a repeatable operating loop.

`grokbot-everything` is a **free, open-source prompt + workflow kit** for Grok Bot, plus an optional tiny xAI Responses API runner. It gives you copy-paste prompts, a role router, research and code workflows, a local memory folder, approval gates and a small multi-agent orchestrator.

<p align="center"><img src="assets/demo.gif" width="860" alt="terminal demo" /></p>

## The 30-second version

```bash
git clone https://github.com/YOUR_USERNAME/grokbot-everything
cd grokbot-everything
./install.sh

grokbot-everything doctor
grokbot-everything prompt chief-of-staff
```

Use the prompt directly in **Grok Bot**, or add `XAI_API_KEY` to run the included CLI against xAI's Responses API:

```bash
export XAI_API_KEY="..."

grokbot-everything run "find the 10 biggest changes in agent tooling this week" --mode research
grokbot-everything swarm "audit this launch plan for hidden failure modes" --agents 5
```

## What this turns Grok into

| Mode | What it does | Output |
|---|---|---|
| `chief` | breaks a goal into jobs, approvals and next actions | morning brief / action plan |
| `research` | searches web + X, deduplicates claims, keeps receipts | sourced research packet |
| `build` | writes, critiques and patches code | implementation + checks |
| `swarm` | sends the same objective to specialized roles, then merges | one reconciled answer |
| `memory` | maintains a compact local context file | reusable working context |
| `operator` | turns a vague request into a tool-ready workflow | execution checklist |

<p align="center"><img src="assets/architecture.svg" width="900" alt="architecture" /></p>

## The operating loop

The point is not “more agents.” The point is **one objective moving through a controlled system**:

```text
GOAL
  ↓
ROUTER ──→ research / code / planning / ops
  ↓
SPECIALISTS ──→ parallel narrow work
  ↓
VERIFIER ──→ sources, tests, conflicts, missing evidence
  ↓
APPROVAL GATE ──→ anything external / expensive / irreversible
  ↓
SYNTHESIZER ──→ one answer + next action
  ↓
MEMORY ──→ only the facts worth carrying forward
```

<p align="center"><img src="assets/workflow.svg" width="900" alt="workflow" /></p>

## Prompt pack

Everything in [`/prompts`](prompts/) is designed to be pasted directly into Grok Bot.

### 1. Chief of Staff

Use when you want Grok to turn a goal into a daily operating system instead of answering once.

```text
You are my AI Chief of Staff. Your job is not to impress me with ideas.
Your job is to reduce the amount of thinking, searching and follow-up I personally do.

For every goal:
1) turn it into 3–7 concrete jobs,
2) decide what can happen in parallel,
3) define what evidence counts as "done",
4) stop before any external, expensive or irreversible action,
5) return one short brief: what changed, what matters, what I need to decide.

Never fabricate progress. Never hide uncertainty. Never contact, publish, buy, delete,
or send anything unless I explicitly approve it.
```

Full version: [`prompts/chief-of-staff.md`](prompts/chief-of-staff.md)

### 2. Research Swarm

```text
Do not give me a search summary. Build an evidence map.
Split the question into independent research lanes, search them in parallel,
deduplicate repeated claims, keep the strongest primary source for each fact,
and flag contradictions instead of averaging them away.
```

Full version: [`prompts/research-swarm.md`](prompts/research-swarm.md)

### 3. Builder + Verifier

```text
One role builds. A different role tries to break it.
The builder may not grade its own work.
Every "done" claim needs either a test, a diff, a source, or an observable result.
```

Full version: [`prompts/builder-verifier.md`](prompts/builder-verifier.md)

## Five ready-made workflows

### Daily opportunity radar

```text
23:00  SCOUT       find new opportunities from public sources
23:30  FILTER      remove repeats, weak fits and stale items
00:00  ANALYST     score upside / effort / evidence / urgency
00:30  VERIFIER    check the top claims and attach receipts
01:00  PLANNER     prepare the next move for each winner
08:00  BRIEF       deliver 3–10 items, no external action
```

See [`workflows/daily-opportunity-radar.yaml`](workflows/daily-opportunity-radar.yaml).

### Repo night shift

Give the team a repo and a narrow objective. Scanner finds issues, triage removes noise, fixer proposes patches, verifier tests, reporter writes the morning log. Auto-merge is **off** by default.

See [`workflows/repo-night-shift.yaml`](workflows/repo-night-shift.yaml).

### Deep research sprint

Five roles: scout, source hunter, skeptic, synthesizer, citation checker.

See [`workflows/deep-research.yaml`](workflows/deep-research.yaml).

## Multi-agent without the theater

`swarm` uses a small set of roles on purpose. You can scale the count, but the repo defaults to **3–8 useful lanes**, not 300 copies of the same prompt.

```bash
grokbot-everything swarm \
  "compare 12 AI coding tools for a 5-person startup" \
  --agents 5
```

The orchestrator asks different roles to attack the objective from different angles, then sends their outputs to a final synthesizer that must preserve disagreements.

## Built-in xAI tools

When `--mode research` is used, the runner can enable xAI server-side `web_search` and `x_search`. `--mode build` can enable code execution. The model is configurable:

```bash
export GROK_MODEL="grok-4.7"
export GROK_SWARM_MODEL="grok-4.20-multi-agent-latest"
```

No SDK is required; the runner uses Python's standard library and the `/v1/responses` endpoint.

## Folder map

```text
.
├── assets/                 # hero, diagrams, demo
├── prompts/                # copy-paste system prompts
├── workflows/              # reusable operating recipes
├── examples/               # finished outputs / formats
├── grokbot_everything/     # tiny xAI API runner
├── install.sh
├── pyproject.toml
└── README.md
```

## The “one stack” idea

People often split the same job across multiple assistants: one for search, one for code, one for writing, another for memory, then a pile of copy/paste between them.

This repo takes the opposite approach: **one Grok-centered operating layer, many explicit roles.**

It is not claiming every model is identical. It is claiming most workflows get better when the *orchestration* is explicit and repeatable.

## Technical references

The optional runner follows xAI's current Responses API conventions:

- Responses API: https://docs.x.ai/developers/rest-api-reference/inference/responses
- Web Search tool: https://docs.grok.com/developers/tools/web-search
- Code Execution tool: https://docs.grok.com/developers/tools/code-execution
- Current model page: https://docs.x.ai/developers/models/grok-4.7

Model availability and pricing can change, so treat the defaults in `.env.example` as editable configuration rather than permanent constants.

## Safety rules that are on by default

- external messages: approval required
- purchases / paid API calls beyond normal model use: approval required
- deletes / destructive changes: approval required
- publishing / posting: approval required
- secrets: never request them inside prompts or commit them
- research: keep source links and separate fact from inference
- code: verifier must be different from builder

## Reality check

This repository is free. **Grok Bot itself is not unlocked by this repo**, and xAI API usage may cost money. Use your existing eligible Grok Bot access for the prompt pack, or set an xAI API key for the optional CLI runner. The project is unofficial and is not affiliated with xAI.

## Start here

```bash
grokbot-everything prompt chief-of-staff
```

Paste it into Grok Bot and answer the five setup questions.

Then try:

```text
Build me the smallest AI team that can remove 5 hours of repetitive work from my week.
Do not optimize for number of agents. Optimize for clean handoffs, evidence and low supervision.
```

---

<p align="center"><b>one goal → the right roles → evidence → approval → action</b></p>
