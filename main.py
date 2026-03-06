from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Literal

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field


class Input(BaseModel):
    project_title: str
    description: str


class State(BaseModel):
    project_title: str
    description: str
    innovation_score: int = 0
    feasibility_score: int = 0
    impact_score: int = 0
    final_score: int = 0
    verdict: str = ""
    feedback: str = ""
    analysis_notes: list[str] = Field(default_factory=list)


class Output(BaseModel):
    project_title: str
    innovation_score: int
    feasibility_score: int
    impact_score: int
    final_score: int
    verdict: Literal["High Potential", "Needs Improvement"]
    feedback: str


INNOVATION_KEYWORDS = {
    "ai",
    "agent",
    "autonomous",
    "novel",
    "first-of-its-kind",
    "generative",
    "predictive",
    "computer vision",
    "blockchain",
    "decentralized",
}

FEASIBILITY_KEYWORDS = {
    "prototype",
    "mvp",
    "roadmap",
    "timeline",
    "budget",
    "team",
    "integration",
    "api",
    "open-source",
    "existing",
    "deployment",
}

IMPACT_KEYWORDS = {
    "healthcare",
    "education",
    "sustainability",
    "climate",
    "community",
    "accessibility",
    "cost",
    "efficiency",
    "safety",
    "inclusion",
    "public",
}


def _clamp_score(value: int) -> int:
    return max(1, min(10, value))


def _keyword_score(text: str, keywords: set[str], base: int = 4) -> int:
    hits = sum(1 for word in keywords if word in text)
    return _clamp_score(base + min(5, hits))


async def analyze_project(state: State) -> dict:
    combined_text = f"{state.project_title} {state.description}".lower()

    innovation_score = _keyword_score(combined_text, INNOVATION_KEYWORDS)
    feasibility_score = _keyword_score(combined_text, FEASIBILITY_KEYWORDS)
    impact_score = _keyword_score(combined_text, IMPACT_KEYWORDS)

    detail_level = len(state.description.split())
    if detail_level >= 60:
        feasibility_score = _clamp_score(feasibility_score + 1)

    if any(token in combined_text for token in {"users", "patients", "students", "citizens"}):
        impact_score = _clamp_score(impact_score + 1)

    return {
        "innovation_score": innovation_score,
        "feasibility_score": feasibility_score,
        "impact_score": impact_score,
        "analysis_notes": [
            f"Detected detail level: {detail_level} words.",
            "Scores derived from keyword coverage and implementation clarity.",
        ],
    }


async def calculate_score(state: State) -> dict:
    weighted = (
        state.innovation_score * 0.4
        + state.feasibility_score * 0.3
        + state.impact_score * 0.3
    )
    final_score = _clamp_score(int(round(weighted)))
    return {"final_score": final_score}


def route_by_potential(state: State) -> Literal["high_potential", "needs_improvement"]:
    if (
        state.final_score >= 8
        and min(state.innovation_score, state.feasibility_score, state.impact_score) >= 6
    ):
        return "high_potential"
    return "needs_improvement"


async def high_potential(state: State) -> Output:
    return Output(
        project_title=state.project_title,
        innovation_score=state.innovation_score,
        feasibility_score=state.feasibility_score,
        impact_score=state.impact_score,
        final_score=state.final_score,
        verdict="High Potential",
        feedback="Strong idea with balanced innovation, practical execution signals, and clear real-world impact.",
    )


async def needs_improvement(state: State) -> Output:
    weak_areas: list[str] = []
    if state.innovation_score < 7:
        weak_areas.append("innovation")
    if state.feasibility_score < 7:
        weak_areas.append("feasibility")
    if state.impact_score < 7:
        weak_areas.append("impact articulation")

    areas = ", ".join(weak_areas) if weak_areas else "overall clarity"
    return Output(
        project_title=state.project_title,
        innovation_score=state.innovation_score,
        feasibility_score=state.feasibility_score,
        impact_score=state.impact_score,
        final_score=state.final_score,
        verdict="Needs Improvement",
        feedback=f"Promising concept, but improve {areas}. Add implementation milestones and measurable outcomes.",
    )


builder = StateGraph(State, input=Input, output=Output)

builder.add_node("analyze_project", analyze_project)
builder.add_node("calculate_score", calculate_score)
builder.add_node("high_potential", high_potential)
builder.add_node("needs_improvement", needs_improvement)

builder.add_edge(START, "analyze_project")
builder.add_edge("analyze_project", "calculate_score")

builder.add_conditional_edges(
    "calculate_score",
    route_by_potential,
    {
        "high_potential": "high_potential",
        "needs_improvement": "needs_improvement",
    },
)

builder.add_edge("high_potential", END)
builder.add_edge("needs_improvement", END)

graph = builder.compile()


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("input.json")
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    result = graph.invoke(payload)
    print(json.dumps(result, indent=2))
