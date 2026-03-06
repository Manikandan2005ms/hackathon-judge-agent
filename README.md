# Autonomous Hackathon Judge Agent

## Project Overview
This project implements a non-chatbot autonomous judging agent using LangGraph orchestration and UiPath-compatible packaging files.

The agent accepts:
- `project_title`
- `description`

It returns structured JSON with:
- `innovation_score`
- `feasibility_score`
- `impact_score`
- `final_score`
- `verdict`
- `feedback`

## Agent Flow
Workflow implemented in `main.py`:
1. `analyze_project`
2. `calculate_score`
3. conditional router (`route_by_potential`)
4. `high_potential` or `needs_improvement`

Flow graph:
- START -> analyze_project -> calculate_score -> decision
- decision -> high_potential -> END
- decision -> needs_improvement -> END

## Folder Structure
```text
hackathon-judge-agent/
  main.py
  langgraph.json
  pyproject.toml
  entry-points.json
  bindings.json
  agent.mermaid
  input.json
  README.md
```

## Installation
```bash
pip install -U pip
pip install uipath-langchain
pip install langgraph
```

UiPath CLI commands:
```bash
uipath new hackathon-agent
uipath init
```

## Run Instructions
Run locally with Python:
```bash
python main.py input.json
```

Run with UiPath CLI:
```bash
uipath run agent --file input.json
```

Package and publish:
```bash
uipath pack
uipath publish --my-workspace
```

## Example Input
```json
{
  "project_title": "AI Smart Waste System",
  "description": "An autonomous AI + IoT solution that predicts waste pickup demand, optimizes collection routes, and provides city dashboards for sustainability outcomes. The team built an MVP with API integration and a phased deployment roadmap for municipal pilots."
}
```

## Example Output
```json
{
  "project_title": "AI Smart Waste System",
  "innovation_score": 8,
  "feasibility_score": 8,
  "impact_score": 9,
  "final_score": 8,
  "verdict": "High Potential",
  "feedback": "Strong and balanced concept with clear novelty, practical execution signals, and meaningful real-world impact."
}
```
