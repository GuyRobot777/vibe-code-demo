# Vibe Code Demo

Describe what you want in plain English. Get working Python back. Watch it run.

This is the vibe coding methodology Ford's Studio Engineer role explicitly requires.

## How It Works
```
You:   "script that reads CSV and finds duplicate rows"
Agent: [writes 40 lines of clean Python]
You:   preview -> approve -> run
Done.
```

## Why This Matters
| Traditional | Vibe Coding |
|---|---|
| Requirements doc | Plain English |
| Sprint ticket | Immediate generation |
| Code review cycle | Syntax + safety scan |
| Weeks | Hours |

## Real-World Application at Ford Studio
The Studio Engineer role needs bespoke Python macros for Catia/3DX:
property setup automation, manikin drop scripts, checklist validators.
Vibe coding builds these in minutes. This tool demonstrates exactly that workflow.

## Usage
```bash
export ANTHROPIC_API_KEY=your_key
python vibe_code.py
```

## Bounty Scanner
`bounty_scanner.py` scans and ranks public bug-bounty programs so you spend
time on the ones worth hunting. It reads **public program metadata only**
(payout range, triage speed, scope, last-active) — it never connects to,
probes, or tests any target. It tells you *where* to look, not how to attack.

```bash
python bounty_scanner.py                     # rank the bundled programs.json
python bounty_scanner.py --bounties-only     # skip VDP / no-pay programs
python bounty_scanner.py --min-bounty 10000  # only high-payout programs
python bounty_scanner.py --scope api         # programs whose scope includes api
python bounty_scanner.py --platform hackerone
python bounty_scanner.py --source URL        # fetch a JSON listing from a URL
python bounty_scanner.py --json ranked.json  # export ranked results
```

Programs are ranked by an opportunity **score** that rewards high payouts,
fast triage, broad scope, and recent activity. Point `--source` at your own
JSON file or a live listing to scan beyond the bundled sample.
