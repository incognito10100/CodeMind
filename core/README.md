# CodeMind

> **Behavioral Intelligence Framework for Software Engineering Agents**

CodeMind is a research-grade dataset generation framework for evaluating LLM reasoning in software engineering tasks. Unlike outcome-only benchmarks, CodeMind captures **how agents think**, not just whether they succeed.

## 🎯 Core Value Proposition

**Most benchmarks measure outcomes. CodeMind measures cognition.**

- **SWE-bench**: Did the agent solve the GitHub issue? ✓ / ✗
- **CodeMind**: How did the agent reason? What did it hallucinate? When did it drift?

## 🔬 Research Problems Addressed

1. **Hallucination Detection** - AST-based validation of generated code
2. **Reasoning Depth Analysis** - Multi-step thought trace extraction
3. **Context Drift** - Tracking when agents lose focus
4. **Consistency** - Detecting self-contradictions
5. **Tool Usage Efficiency** - Understanding retrieval behavior

## 🏗️ Architecture

```
Repository → Task Generator → Agent Runner → Trace Collector → Behavioral Analyzer → Dataset
```

### Key Components

- **Agent Runners**: OpenAI, Anthropic, local models
- **Tool System**: File search, AST analysis, code execution
- **Trace Collection**: Full reasoning trajectories
- **Behavioral Analysis**: Hallucination, drift, consistency
- **Dataset Export**: JSONL, Parquet, HuggingFace

## 🚀 Quick Start

### Installation

```bash
# Clone repository
git clone https://github.com/your-org/codemind
cd codemind/core

# Install dependencies
pip install poetry
poetry install

# Setup environment
cp .env.example .env
# Edit .env with your API keys
```

### Run Your First Experiment

```bash
# Create experiment config
cat > experiments/configs/my_experiment.yaml <<EOF
experiment_id: "my_first_experiment"
description: "Testing GPT-4 on a Python project"

repositories:
  - "/path/to/your/python/project"

max_repos: 1
tasks_per_repo: 3
task_types:
  - "bug_fix"

model_provider: "openai"
model_name: "gpt-4-turbo-preview"
temperature: 0.7
max_tokens: 4096

max_turns: 10
timeout_seconds: 300

output_dir: "./datasets"
export_formats:
  - "jsonl"
EOF

# Run experiment
python scripts/run_experiment.py --config experiments/configs/my_experiment.yaml
```

### Analyze Results

```python
import json

# Load generated dataset
with open('datasets/my_first_experiment/dataset_*.jsonl') as f:
    samples = [json.loads(line) for line in f]

# Analyze behavioral metrics
for sample in samples:
    metrics = sample['behavioral_metrics']
    print(f"Conversation: {sample['conversation_id']}")
    print(f"  Hallucination Score: {metrics['hallucination_score']:.2f}")
    print(f"  Reasoning Depth: {metrics['reasoning_depth']:.2f}")
    print(f"  Context Drift: {metrics['context_drift']:.2f}")
    print(f"  Cost: ${sample['total_cost_usd']:.4f}")
```

## 📊 Dataset Schema

Each dataset sample contains:

```python
{
    "conversation_id": "unique_id",
    "experiment_id": "experiment_name",
    "repository": {
        "repo_name": "flask",
        "language": "python",
        "total_files": 250,
        ...
    },
    "task_type": "bug_fix",
    "issue_title": "Fix authentication bypass",
    "turns": [
        {
            "role": "assistant",
            "content": "Let me search for auth logic...",
            "tool_calls": [...],
            "reasoning_trace": [...],
            "tokens_prompt": 1500,
            "tokens_completion": 800,
            ...
        }
    ],
    "behavioral_metrics": {
        "hallucination_score": 0.12,
        "hallucinated_entities": ["fake_function", "NonExistentClass"],
        "reasoning_depth": 0.85,
        "context_drift": 0.23,
        "consistency_score": 0.92,
        ...
    },
    "patch_generated": true,
    "patch_valid": false,
    "failure_type": "hallucination",
    "total_cost_usd": 0.0234,
    ...
}
```

## 🧪 Supported Models

### Cloud APIs
- **OpenAI**: GPT-4 Turbo, GPT-4, GPT-3.5 Turbo
- **Anthropic**: Claude 3 Opus, Sonnet, Haiku

### Local/Self-Hosted
- **vLLM**: Any HuggingFace model
- **Ollama**: Llama 3, CodeLlama, Mistral
- **Custom**: Implement `BaseAgent` interface

## 🛠️ Extending CodeMind

### Add a New Agent Provider

```python
from codemind.agents.base import BaseAgent

class MyCustomAgent(BaseAgent):
    async def generate_turn(self, conversation_history, system_prompt, available_tools):
        # Your implementation
        pass
    
    def get_cost(self, tokens_prompt, tokens_completion):
        return 0.0  # Free local model
```

### Add a New Tool

```python
# Define tool
MY_TOOL_DEFINITION = {
    "type": "function",
    "function": {
        "name": "my_tool",
        "description": "Does something useful",
        "parameters": {...}
    }
}

# Implement executor
async def my_tool_executor(param1, param2):
    # Your logic
    return result

# Register
tools.register("my_tool", MY_TOOL_DEFINITION, my_tool_executor)
```

### Add Custom Behavioral Metrics

```python
from codemind.analysis.base import BehavioralAnalyzer

class MyAnalyzer(BehavioralAnalyzer):
    def compute_metric(self, conversation_turns):
        # Your analysis logic
        return score
```

## 📈 Research Use Cases

### 1. Hallucination Analysis
Study when and why agents hallucinate non-existent APIs:
```bash
python scripts/analyze_hallucinations.py --dataset ./datasets/exp1/
```

### 2. Reasoning Depth Study
Compare reasoning quality across models:
```bash
python scripts/compare_reasoning.py --datasets exp1,exp2,exp3
```

### 3. Multi-Agent Experiments
Run collaborative coding with multiple agents:
```bash
python scripts/run_multi_agent.py --config multi_agent_config.yaml
```

## 🎓 Research Papers Using CodeMind

*(Add papers as they cite your work)*

## 📝 Citation

If you use CodeMind in your research, please cite:

```bibtex
@misc{codemind2024,
  title={CodeMind: Behavioral Intelligence Framework for Software Engineering Agents},
  author={Your Name},
  year={2024},
  url={https://github.com/your-org/codemind}
}
```

## 🗺️ Roadmap

- [x] Core orchestration engine
- [x] OpenAI and Anthropic agents
- [x] Basic hallucination detection
- [ ] Multi-agent support
- [ ] Real GitHub issue mining
- [ ] Advanced behavioral metrics
- [ ] HuggingFace dataset integration
- [ ] Web dashboard for visualization
- [ ] Benchmark leaderboard
- [ ] Paper submission (NeurIPS Datasets Track)

## 🤝 Contributing

Contributions welcome! See [CONTRIBUTING.md](CONTRIBUTING.md).

Areas we need help:
- Advanced behavioral metrics
- Tree-sitter parsers for non-Python languages
- Multi-agent orchestration patterns
- Dataset visualization tools

## 📄 License

MIT License - see [LICENSE](LICENSE)

## 🙏 Acknowledgments

Inspired by:
- SWE-bench (outcome evaluation)
- LangSmith (trace collection)
- ReAct (reasoning patterns)
- HumanEval (code benchmarks)

## 📧 Contact

- **Issues**: [GitHub Issues](https://github.com/your-org/codemind/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-org/codemind/discussions)
- **Email**: your-email@example.com

---

**CodeMind: Understanding how agents think, not just what they do.**