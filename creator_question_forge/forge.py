#!/usr/bin/env python3
"""Turn a creator dossier and evidence notes into interview arcs."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


RISK_TERMS = {
    "health": "Avoid medical conclusions; ask about sources and personal experience boundaries.",
    "science": "Separate cited research from interpretation.",
    "growth": "Avoid certain-outcome framing.",
    "ai": "Ask for concrete workflow evidence, not vague automation claims.",
    "career": "Avoid universal advice; ask for context and tradeoffs.",
    "controversy": "Keep framing neutral and source-backed.",
}


@dataclass
class QuestionForgeOutput:
    title: str
    generated_at: str
    workflow_role: str
    guest: str
    topic: str
    evidence_table: list[dict[str, str]] = field(default_factory=list)
    question_arcs: list[dict[str, Any]] = field(default_factory=list)
    segment_plan: list[dict[str, str]] = field(default_factory=list)
    risk_review: list[dict[str, str]] = field(default_factory=list)
    short_form_angles: list[str] = field(default_factory=list)
    approval_gates: list[str] = field(default_factory=list)
    limits: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "generated_at": self.generated_at,
            "workflow_role": self.workflow_role,
            "guest": self.guest,
            "topic": self.topic,
            "evidence_table": self.evidence_table,
            "question_arcs": self.question_arcs,
            "segment_plan": self.segment_plan,
            "risk_review": self.risk_review,
            "short_form_angles": self.short_form_angles,
            "approval_gates": self.approval_gates,
            "limits": self.limits,
        }


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def evidence_rows(dossier: dict[str, Any], brief: dict[str, Any], dashboard: dict[str, Any]) -> list[dict[str, str]]:
    rows = []
    for item in dossier.get("sources", []):
        rows.append({
            "label": str(item.get("label") or "Untitled source"),
            "type": str(item.get("type") or "source"),
            "note": str(item.get("note") or ""),
            "use": "question evidence",
        })
    for item in brief.get("evidence", [])[:3]:
        rows.append({"label": str(item), "type": "operating-brief", "note": "Batch 05 context", "use": "workflow context"})
    for item in dashboard.get("evidence_links", [])[:3]:
        rows.append({"label": str(item), "type": "service-dashboard", "note": "scope evidence", "use": "workflow context"})
    return rows


def risk_review(dossier: dict[str, Any], dashboard: dict[str, Any]) -> list[dict[str, str]]:
    blob = " ".join([
        str(dossier.get("topic", "")),
        " ".join(str(item) for item in dossier.get("claims_to_probe", [])),
        " ".join(str(item.get("risk", "")) for item in dashboard.get("risks", [])),
    ]).lower()
    risks = []
    for term, mitigation in RISK_TERMS.items():
        if term in blob:
            risks.append({"risk": term, "mitigation": mitigation})
    for item in dashboard.get("risks", [])[:3]:
        risks.append({"risk": str(item.get("risk", "workflow risk")), "mitigation": str(item.get("mitigation", "Review before publishing."))})
    if not risks:
        risks.append({"risk": "source strength", "mitigation": "Keep questions framed as inquiry until evidence is checked."})
    seen = set()
    deduped = []
    for risk in risks:
        key = (risk["risk"].lower(), risk["mitigation"].lower())
        if key not in seen:
            seen.add(key)
            deduped.append(risk)
    return deduped


def build_question_arcs(dossier: dict[str, Any]) -> list[dict[str, Any]]:
    guest = str(dossier.get("guest") or "Guest")
    topic = str(dossier.get("topic") or "the topic")
    claims = dossier.get("claims_to_probe") or []
    arcs = [
        {
            "arc": "origin and context",
            "intent": "Establish background without hype.",
            "questions": [
                f"What first made {topic} worth serious attention for you?",
                "What do people usually misunderstand about this area?",
                "What evidence changed your mind most recently?",
            ],
        },
        {
            "arc": "evidence and tradeoffs",
            "intent": "Separate proof, interpretation, and limits.",
            "questions": [
                "Which claim here has the strongest public evidence?",
                "Where does the evidence become weaker or more contextual?",
                "What would make you update your position?",
            ],
        },
        {
            "arc": "workflow and action",
            "intent": "Turn insight into grounded practice.",
            "questions": [
                f"If someone wanted to apply one idea from {guest}, what should they try first?",
                "What should they avoid overgeneralizing?",
                "What checklist would keep the advice honest?",
            ],
        },
    ]
    if claims:
        arcs.append({
            "arc": "claim-by-claim probe",
            "intent": "Pressure-test the highest-impact statements.",
            "questions": [f"What source best supports this claim: {claim}" for claim in claims[:5]],
        })
    return arcs


def segment_plan(arcs: list[dict[str, Any]]) -> list[dict[str, str]]:
    return [
        {
            "segment": f"{index}. {arc['arc']}",
            "duration": "6-10 minutes",
            "purpose": arc["intent"],
            "approval_check": "Keep claim language source-backed before clipping or posting.",
        }
        for index, arc in enumerate(arcs, start=1)
    ]


def short_form_angles(dossier: dict[str, Any], arcs: list[dict[str, Any]]) -> list[str]:
    topic = str(dossier.get("topic") or "the topic")
    return [
        f"The most misunderstood part of {topic}",
        f"What evidence would change your mind about {topic}?",
        "The strongest claim versus the weakest source",
        "A practical checklist before applying the advice",
        f"One question that made the {topic} conversation more honest",
    ][: max(3, min(5, len(arcs) + 1))]


def build_output(dossier: dict[str, Any], brief: dict[str, Any], dashboard: dict[str, Any]) -> QuestionForgeOutput:
    arcs = build_question_arcs(dossier)
    guest = str(dossier.get("guest") or "Guest")
    topic = str(dossier.get("topic") or "Interview Topic")
    return QuestionForgeOutput(
        title=f"{guest} Question Forge",
        generated_at=datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        workflow_role="input/source -> agent/eval -> evidence -> synthesis/action -> human approval",
        guest=guest,
        topic=topic,
        evidence_table=evidence_rows(dossier, brief, dashboard),
        question_arcs=arcs,
        segment_plan=segment_plan(arcs),
        risk_review=risk_review(dossier, dashboard),
        short_form_angles=short_form_angles(dossier, arcs),
        approval_gates=[
            "Human approval before publishing question set.",
            "Human approval before clipping, posting, or writing public captions.",
            "Verify source rows before using claims in titles or hooks.",
            "Do not include private guest data unless explicitly approved.",
            "Do not imply paid work, adoption, or public-use results.",
        ],
        limits=[
            "Fixture-based creator workflow demo.",
            "Does not verify facts automatically.",
            "Does not use private guest data.",
            "Does not post, schedule, scrape, or call external APIs.",
        ],
    )


def markdown(output: QuestionForgeOutput) -> str:
    lines = [
        "# Creator Question Forge",
        "",
        f"Title: {output.title}",
        f"Guest: {output.guest}",
        f"Topic: {output.topic}",
        f"Generated: {output.generated_at}",
        f"Workflow role: {output.workflow_role}",
        "",
        "## Evidence Table",
    ]
    for row in output.evidence_table:
        lines.append(f"- {row['label']} | {row['type']} | {row['use']} | {row['note']}")
    lines.extend(["", "## Question Arcs"])
    for arc in output.question_arcs:
        lines.extend([f"### {arc['arc']}", f"Intent: {arc['intent']}"])
        lines.extend(f"- {question}" for question in arc["questions"])
        lines.append("")
    lines.extend(["## Segment Plan"])
    for segment in output.segment_plan:
        lines.append(f"- {segment['segment']} | {segment['duration']} | {segment['purpose']} | {segment['approval_check']}")
    lines.extend(["", "## Risk Review"])
    for risk in output.risk_review:
        lines.append(f"- {risk['risk']}: {risk['mitigation']}")
    lines.extend(["", "## Short-Form Angles", *[f"- {item}" for item in output.short_form_angles]])
    lines.extend(["", "## Approval Gates", *[f"- {item}" for item in output.approval_gates]])
    lines.extend(["", "## Limits", *[f"- {item}" for item in output.limits], ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Forge evidence-backed creator interview questions from local inputs.")
    parser.add_argument("--source", type=Path, required=True, help="Creator or guest dossier JSON.")
    parser.add_argument("--brief", type=Path, required=True, help="Operating brief JSON.")
    parser.add_argument("--dashboard", type=Path, required=True, help="Service dashboard JSON.")
    parser.add_argument("--out", type=Path, required=True, help="Markdown output path.")
    parser.add_argument("--json-out", type=Path, help="Optional JSON output path.")
    args = parser.parse_args()

    output = build_output(load_json(args.source), load_json(args.brief), load_json(args.dashboard))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(markdown(output), encoding="utf-8")
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(output.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": "ok", "guest": output.guest, "arcs": len(output.question_arcs), "risks": len(output.risk_review), "out": str(args.out)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
