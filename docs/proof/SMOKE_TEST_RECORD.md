# Smoke Test Record

Package: `creator-question-forge`
Date: 2026-06-24

Commands to rerun from the repo root:

```bash
python3 -B -m unittest discover -s tests
python3 -B -m creator_question_forge --source fixtures/guest-dossier.json --brief fixtures/operating-brief.json --dashboard fixtures/service-dashboard.json --out docs/demo-output/question-arc.md --json-out docs/demo-output/question-arc.json
python3 -B -m creator_question_forge --source fixtures/minimal-dossier.json --brief fixtures/operating-brief.json --dashboard fixtures/service-dashboard.json --out docs/demo-output/minimal-question-arc.md --json-out docs/demo-output/minimal-question-arc.json
python3 -B ../repo-factory-auditor-skillpack/repo-factory-proof-auditor/scripts/audit_repo.py . --json
python3 -B ../deployment-secret-gate/deployment_secret_gate/gate.py . --json
```

Expected results:

- Unit tests pass.
- Guest dossier fixture creates Markdown and JSON question plan.
- Minimal dossier fixture creates core arcs.
- Repo self-audit passes.
- Deployment secret gate passes.

