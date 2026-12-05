# CodeMind

### Behavioral Intelligence Framework for Software Engineering Agents

CodeMind is a research-oriented framework for studying and evaluating how software engineering agents behave while solving coding tasks. Rather than measuring only whether an agent produces a successful solution, CodeMind focuses on the process behind that solution: reasoning traces, repository exploration, tool usage, hallucinated code references, context drift, consistency, and failure patterns.

The framework combines repository analysis, task generation, multi-turn agent orchestration, behavioral analysis, and structured dataset generation in one workflow.

**Project Status:** Completed  
**Version:** 0.1.0  
**Primary Language:** Python 3.10+

---

## Overview

Software engineering agents are commonly evaluated through task completion and code correctness. However, these outcomes alone do not explain how an agent arrived at its solution or where its reasoning process failed.

CodeMind is designed to capture this missing behavioral information.

It provides infrastructure to:

- Load and inspect software repositories.
- Generate software engineering tasks.
- Evaluate LLM-based coding agents through multi-turn interactions.
- Record conversation histories, reasoning traces, and tool calls.
- Analyse hallucinated code entities and behavioural inconsistencies.
- Measure repository retrieval and tool-use behaviour.
- Compile structured evaluation datasets.
- Export datasets for further research and analysis.

The central idea is to study **how software engineering agents work, not just what they produce.**

---

## Key Features

### 1. Multi-Provider Agent Framework

CodeMind uses a provider-agnostic agent interface, allowing different language model providers to be integrated through a common abstraction.

Supported agent implementations include:

- OpenAI
- Anthropic

The experiment runner also contains an Ollama integration path.

The shared agent interface supports asynchronous generation, streaming, tool calling, conversation history, and token-cost tracking.

### 2. Repository Analysis

CodeMind can load repositories from GitHub URLs or local directories.

Repository loading supports:

- Repository cloning and local inspection.
- File and directory analysis.
- Repository metadata extraction.
- Python source-code inspection.
- Commit and branch metadata.

This provides the codebase context required for software engineering tasks.

### 3. Task Generation

The framework generates software engineering tasks using predefined templates and repository context.

Supported task categories include:

| Task type | Description |
|---|---|
| Bug fixing | Identify and resolve software defects. |
| Refactoring | Improve code structure and maintainability. |
| Debugging | Investigate unexpected behaviour and errors. |
| Feature requests | Implement additional functionality. |
| Test generation | Create tests for existing functionality. |

Task schemas also include architecture and code-review categories.

### 4. Agent Orchestration

The conversation orchestrator manages multi-turn interactions between agents and repositories.

It is responsible for:

- Managing conversation history.
- Coordinating agent responses.
- Handling tool execution.
- Collecting interaction traces.
- Tracking termination conditions.
- Compiling structured conversation samples.

The framework preserves interaction-level information rather than reducing an experiment to a final answer.

### 5. Behavioral Analysis

CodeMind includes analysis components designed to examine different types of agent behaviour.

**Hallucination Detection**

Uses Python Abstract Syntax Trees (ASTs) to inspect generated code and compare referenced functions, classes, methods, and other entities against repository-derived ground truth.

**Context Drift Detection**

Examines reasoning steps against the original task description to identify possible deviations from the task.

**Consistency Analysis**

Checks consecutive reasoning steps for simple contradiction patterns.

These components provide initial behavioural indicators. Context drift and consistency analysis use heuristic methods rather than fully implemented embedding-based or natural-language-inference evaluation.

### 6. Repository Search and Navigation

The file search module provides tools for agents to explore repository contents.

Implemented capabilities include:

- Keyword-based file search.
- Python function and class definition lookup.
- File-content retrieval.
- Symbol usage search.
- Context extraction around matching lines.

Semantic vector search is included as an interface but currently falls back to keyword search.

### 7. Structured Dataset Generation

CodeMind uses Pydantic schemas to represent experimental data consistently.

The dataset structure captures:

- Experiment and conversation identifiers.
- Repository metadata.
- Task descriptions and categories.
- Model configuration.
- Conversation turns.
- Reasoning traces.
- Retrieved files.
- Tool calls and execution details.
- Behavioral metrics.
- Generated patches and modification information.
- Failure categories.
- Token usage, cost, and execution duration.

### 8. Dataset Export

Generated samples can be exported into multiple formats:

| Format | Purpose |
|---|---|
| JSONL | Line-by-line processing and research pipelines. |
| Parquet | Structured storage and analytics. |
| HuggingFace Datasets | Dataset preparation and machine learning workflows. |

The dataset builder also supports metadata generation and dataset version tracking.

---

## Architecture

CodeMind follows a modular architecture in which each component handles a distinct stage of the evaluation workflow.

```text
CodeMind
│
├── Repository Loading
│   └── RepositoryLoader
│
├── Task Generation
│   └── TaskGenerator
│
├── Agent Framework
│   ├── BaseAgent
│   ├── OpenAIAgent
│   └── AnthropicAgent
│
├── Agent Orchestration
│   ├── ConversationOrchestrator
│   └── ToolRegistry
│
├── Repository Tools
│   └── FileSearchTool
│
├── Behavioral Analysis
│   ├── HallucinationDetector
│   ├── ContextDriftDetector
│   └── ConsistencyAnalyzer
│
└── Dataset Generation
    ├── DatasetBuilder
    └── DatasetVersioner
```

### Project Structure

```text
CodeMind/
│
├── core/
│   ├── codemind/
│   │   ├── agents/
│   │   │   ├── base.py
│   │   │   ├── openai_agent.py
│   │   │   └── anthropic_agent.py
│   │   │
│   │   ├── analysis/
│   │   │   └── hallucination.py
│   │   │
│   │   ├── dataset/
│   │   │   └── builder.py
│   │   │
│   │   ├── loaders/
│   │   │   └── repository.py
│   │   │
│   │   ├── orchestration/
│   │   │   └── conversation.py
│   │   │
│   │   ├── schemas/
│   │   │   └── dataset.py
│   │   │
│   │   ├── tasks/
│   │   │   └── generator.py
│   │   │
│   │   └── tools/
│   │       └── file_search.py
│   │
│   ├── experiments/
│   │   └── configs/
│   │       └── gpt4_python.yaml
│   │
│   ├── scripts/
│   │   └── run_experiment.py
│   │
│   └── pyproject.toml
│
├── datasets/
│
├── repo_cache/
│
└── README.md
```

---

## Installation

### Requirements

- Python 3.10 or later
- Poetry
- Git
- API credentials for the selected hosted model provider

### 1. Clone the repository

```bash
git clone https://github.com/incognito10100/CodeMind.git
cd CodeMind
```

### 2. Navigate to the core directory

```bash
cd core
```

### 3. Install dependencies

```bash
poetry install
```

Alternatively, activate the Poetry environment:

```bash
poetry shell
```

### 4. Configure API credentials

Set the API credentials required by your selected model provider in your environment.

For example, on Windows PowerShell:

```powershell
$env:OPENAI_API_KEY="your_api_key"
```

For Anthropic:

```powershell
$env:ANTHROPIC_API_KEY="your_api_key"
```

Keep API credentials private. Do not commit API keys to the repository.

---

## Running an Experiment

CodeMind uses YAML configuration files to define experiments.

An example configuration is available at:

```text
core/experiments/configs/gpt4_python.yaml
```

The configuration specifies:

- Experiment identifier and description.
- Repository URLs.
- Maximum repositories.
- Tasks per repository.
- Task categories.
- Model provider and model name.
- Temperature and token limits.
- Maximum conversation turns.
- Timeout settings.
- Dataset export formats.

### Example Configuration

```yaml
experiment_id: "gpt4_python_repos_v1"

description: "GPT-4 evaluation on Python repositories"

repositories:
  - https://github.com/username/repository

max_repos: 3

tasks_per_repo: 5

task_types:
  - "bug_fix"
  - "refactoring"
  - "debugging"

model_provider: "openai"
model_name: "gpt-4-turbo-preview"

temperature: 0.7
max_tokens: 4096

max_turns: 10
timeout_seconds: 300

output_dir: "./datasets"

export_formats:
  - "jsonl"
  - "parquet"
```

Replace the example repository URL with a repository you want to evaluate.

### Execute

From the `core/` directory, run:

```bash
python scripts/run_experiment.py \
  --config experiments/configs/gpt4_python.yaml \
  --output-dir ./datasets \
  --verbose
```

On Windows PowerShell, the same command can be run on one line:

```powershell
python scripts/run_experiment.py --config experiments/configs/gpt4_python.yaml --output-dir ./datasets --verbose
```

---

## Dataset Output

Generated datasets are organised by experiment identifier.

A typical output structure is:

```text
datasets/
│
└── gpt4_python_repos_v1/
    │
    ├── dataset_*.jsonl
    ├── dataset_*.parquet
    └── metadata.json
```

The metadata file records information such as:

- Experiment identifier.
- Dataset version.
- Number of samples.
- Total tokens.
- Estimated API cost.
- Models used.
- Task categories.
- Repositories included.

### Loading a JSONL Dataset

```python
import json

samples = []

with open("datasets/example/dataset.jsonl", "r", encoding="utf-8") as file:
    for line in file:
        samples.append(json.loads(line))

print("Total samples:", len(samples))

for sample in samples:
    print("Conversation:", sample["conversation_id"])
    print("Task:", sample["task_type"])
    print("Failure:", sample["failure_type"])
```

### Loading a HuggingFace Dataset

```python
from datasets import load_from_disk

dataset = load_from_disk("./datasets/example")

print(dataset)
```

---

## Behavioral Evaluation Dimensions

CodeMind's data model is designed to represent several dimensions of software engineering agent behaviour.

| Dimension | Metric or information captured |
|---|---|
| Hallucination | Hallucinated code entities and hallucination score. |
| Reasoning | Reasoning steps and reasoning depth. |
| Context management | Context drift and context switches. |
| Consistency | Consistency score and contradiction count. |
| Uncertainty | Uncertainty score. |
| Retrieval | Retrieval precision and optional recall. |
| Tool usage | Total and failed tool calls, usage efficiency. |
| Execution | Patch information, test results, and errors. |
| Performance | Tokens, cost, and execution duration. |

These fields define the dataset schema. Not every metric is backed by a fully implemented measurement algorithm; heuristic and placeholder-based metrics should be interpreted accordingly.

---

## Technology Stack

| Technology | Role |
|---|---|
| Python | Core implementation |
| Pydantic | Data validation and schemas |
| OpenAI API | Model integration |
| Anthropic API | Model integration |
| LangChain / LangGraph | Agent orchestration dependencies |
| GitPython | Repository operations |
| Tree-sitter | Code parsing dependency |
| AST | Python source analysis |
| PyArrow | Parquet export |
| HuggingFace Datasets | Dataset export |
| Poetry | Dependency management |
| Click | Command-line interface |
| Loguru | Logging |
| PyYAML | Experiment configuration |

---

## Current Scope and Limitations

The project provides a functional foundation for research-oriented agent evaluation. Some advanced capabilities remain outside its implemented scope.

| Component | Current implementation |
|---|---|
| OpenAI agent | Implemented |
| Anthropic agent | Implemented |
| Ollama integration | Present in experiment runner |
| Repository loading | Implemented |
| Task generation | Template-based |
| Multi-turn orchestration | Implemented |
| Keyword search | Implemented |
| AST definition lookup | Implemented |
| Vector search | Placeholder; falls back to keyword search |
| Hallucination detection | Basic AST-based analysis |
| Context drift | Heuristic-based |
| Consistency analysis | Heuristic-based |
| JSONL export | Implemented |
| Parquet export | Implemented |
| HuggingFace export | Implemented |
| Automated test execution | Not implemented |
| Real GitHub issue mining | Not implemented |
| Full multi-language analysis | Not implemented |

The framework currently focuses primarily on Python repositories. Its behavioural metrics are intended as initial research instruments, not definitive measures of agent intelligence or correctness.

---

## Research Motivation

CodeMind explores a process-oriented approach to evaluating software engineering agents.

Traditional evaluation often concentrates on the final output: whether generated code passes tests, whether a bug was fixed, or whether a requested feature was implemented.

However, two agents can produce similar outcomes through very different interaction patterns.

One may navigate a repository efficiently, use relevant tools, and maintain consistency. Another may rely on unsupported assumptions, reference non-existent code entities, or drift away from the original task.

Capturing these differences can provide a richer understanding of agent behaviour.

CodeMind provides a foundation for investigating questions such as:

- How do agents explore unfamiliar codebases?
- How frequently do agents reference non-existent code entities?
- What patterns of context drift emerge during multi-turn coding tasks?
- How does tool usage relate to task-solving behaviour?
- What behavioural indicators distinguish successful and unsuccessful interactions?

---

## License

No license information is specified here. Refer to the repository's license file or contact the repository owner before redistributing or using the project under particular licensing terms.

---

## Author

**Umer Abdullah**

- GitHub: [@incognito10100](https://github.com/incognito10100)
- Repository: [CodeMind](https://github.com/incognito10100/CodeMind)

---

*CodeMind — Understanding the behaviour behind software engineering agents.*
