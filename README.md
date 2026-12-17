
---
title: OpenEnv Support Ticket Env
emoji: 🎫
colorFrom: blue
colorTo: yellow
sdk: docker
pinned: false
license: mit
short_description: AI-powered customer support ticket simulation using OpenEnv.
---

# OpenEnv Support Ticket Environment

An AI-powered customer support ticket environment built using **OpenEnv and FastAPI**. It simulates real-world customer support scenarios where an AI agent classifies tickets, responds to customers, and escalates complex issues to human support.

## Project Overview

This project evaluates an AI agent's ability to handle customer support workflows across three difficulty levels.

The agent interacts with a stateful ticket environment and receives rewards based on classification accuracy, response quality, and appropriate escalation.

## Key Features

- Customer support ticket simulation.
- AI-powered ticket classification.
- Automated customer response generation.
- Human escalation for complex issues.
- Rule-based fallback agent.
- OpenAI-compatible LLM integration.
- Reward-based evaluation system.
- Stateful environment with workflow tracking.
- Automated unit testing.

## Ticket Scenarios

| Difficulty | Scenario | Expected Workflow |
|---|---|---|
| Easy | Delayed delivery | Classify → Respond |
| Medium | Damaged product | Classify → Respond → Escalate |
| Hard | Payment deducted, order not confirmed | Classify → Escalate |

## Technology Stack

- Python
- FastAPI
- OpenEnv
- Pydantic
- OpenAI-compatible API
- Docker
- Unittest
- Git and GitHub

## Project Architecture

```text
openenv-support-ticket-env/
│
├── env/
│   ├── environment.py
│   ├── models.py
│   ├── grader.py
│   └── tasks.py
│
├── server/
│   └── app.py
│
├── tests/
│   └── test_environment.py
│
├── Dockerfile
├── requirements.txt
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Sathish120804/openenv-support-ticket-env.git
cd openenv-support-ticket-env
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the API server

```bash
python -m uvicorn server.app:app --host 127.0.0.1 --port 8000
```

### 4. Access the API documentation

Open:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check API status |
| POST | `/reset` | Create a ticket |
| GET | `/state` | Get current ticket state |
| POST | `/step` | Execute an individual action |
| POST | `/run-agent` | Run the AI agent automatically |

### Reset a ticket

```http
POST /reset?difficulty=medium
```

Supported difficulties:

- `easy`
- `medium`
- `hard`

### Run the agent

```http
POST /run-agent
```

The agent automatically performs the required workflow for the selected ticket.

## AI Agent Workflow

The agent follows a structured decision-making process:

1. Observe the customer query and previous actions.
2. Classify the support ticket.
3. Generate an appropriate customer response when required.
4. Escalate issues that require human intervention.
5. Receive rewards based on action quality and workflow completion.

The environment supports an OpenAI-compatible LLM when configured and uses a rule-based fallback when the LLM is unavailable.

## Testing

Run the automated unit tests:

```bash
python -m unittest discover -s tests -v
```

### Current Test Results

- 12 unit tests passed.
- Easy scenario: Passed.
- Medium scenario: Passed.
- Hard scenario: Passed.
- Medium response quality: 1.0.
- Required escalation workflows: Completed.

## Reward and Evaluation

The environment evaluates agent actions using:

- Classification accuracy.
- Response relevance.
- Customer empathy.
- Actionable support guidance.
- Appropriate escalation.
- Workflow completion.

Each action generates a reward score and feedback to help evaluate agent performance.

## Future Improvements

- More diverse customer support scenarios.
- Improved LLM-based decision-making.
- Conversation memory and context handling.
- Advanced agent evaluation.
- Additional ticket categories and workflows.

## License

This project is licensed under the MIT License.
