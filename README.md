# Creator Question Forge

Local CLI for turning a creator/guest dossier plus evidence notes into question arcs, segment plan, risk review, source table, short-form angles, and human approval gates.

## Workflow Chain

```text
input/source
  -> agent/eval
  -> evidence
  -> synthesis/action
  -> human approval
```

## Agent-Tech Workflow Fit

- Workflow role: agent/eval + evidence + synthesis/action + human approval.
- Upstream connection: `personal-memory-goal-brain` operating brief and `ai-automation-service-dashboard` scope output.
- Downstream connection: creator interview plan, short-form angle review, publishing checklist, and approval packet.
- Proof artifact: Markdown and JSON question arcs in `docs/demo-output/`.
- Test command: `python3 -B -m unittest discover -s tests`.
- Public proof note: "I turned the Batch 05 operating brief and service dashboard into a creator question forge for evidence-backed interview planning."
- License / inspiration risk: original local implementation; no copied third-party code or assets.

## Quick Start

Run:

```bash
python3 -B -m creator_question_forge \
  --source fixtures/guest-dossier.json \
  --brief fixtures/operating-brief.json \
  --dashboard fixtures/service-dashboard.json \
  --out docs/demo-output/question-arc.md \
  --json-out docs/demo-output/question-arc.json

python3 -B -m creator_question_forge \
  --source fixtures/minimal-dossier.json \
  --brief fixtures/operating-brief.json \
  --dashboard fixtures/service-dashboard.json \
  --out docs/demo-output/minimal-question-arc.md

python3 -B -m unittest discover -s tests
```

Sample input:

- `fixtures/guest-dossier.json`
- `fixtures/minimal-dossier.json`
- `fixtures/operating-brief.json`
- `fixtures/service-dashboard.json`

Example output:

- `docs/demo-output/question-arc.md`
- `docs/demo-output/question-arc.json`
- `docs/demo-output/minimal-question-arc.md`

Verify the package by running the tests, regenerating both sample outputs, and checking that source rows, risk review, and approval gates remain visible.

## Privacy and Safety

- Local file input only.
- No private guest data.
- No external APIs or model calls.
- No scraping, posting, scheduling, or outreach automation.
- No API key is required. Future Kimi/NVIDIA support must use `NVIDIA_API_KEY` through backend/local-server code only.
- Human approval required before publishing questions, clips, captions, or public claims.

## Limits

- Fixture-based creator workflow demo.
- Does not verify facts automatically.
- Does not replace human interview prep.
- Output quality depends on the dossier and source notes.

