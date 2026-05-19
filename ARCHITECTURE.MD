# CodeMind Project Structure

Complete overview of the codebase architecture.

## Directory Tree

```
codemind/
├── core/                                   # Main Python package
│   ├── codemind/                          # Core library
│   │   ├── __init__.py                   # Package exports
│   │   │
│   │   ├── schemas/                      # Data contracts
│   │   │   ├── __init__.py
│   │   │   └── dataset.py               # ✅ COMPLETE - Core schemas
│   │   │
│   │   ├── agents/                       # LLM agent implementations
│   │   │   ├── __init__.py
│   │   │   ├── base.py                  # ✅ COMPLETE - Abstract interface
│   │   │   ├── openai_agent.py          # ✅ COMPLETE - GPT-4 implementation
│   │   │   └── anthropic_agent.py       # ✅ COMPLETE - Claude implementation
│   │   │
│   │   ├── orchestration/               # Conversation management
│   │   │   ├── __init__.py
│   │   │   └── conversation.py          # ✅ COMPLETE - Multi-turn orchestrator
│   │   │
│   │   ├── loaders/                     # Repository ingestion
│   │   │   ├── __init__.py
│   │   │   └── repository.py            # ✅ COMPLETE - GitHub clone & parse
│   │   │
│   │   ├── tasks/                       # Task generation
│   │   │   ├── __init__.py
│   │   │   └── generator.py             # ✅ COMPLETE - Synthetic bug generation
│   │   │
│   │   ├── tools/                       # Agent tools
│   │   │   ├── __init__.py
│   │   │   └── file_search.py           # ✅ COMPLETE - File search tool
│   │   │
│   │   ├── analysis/                    # Behavioral analysis
│   │   │   ├── __init__.py
│   │   │   └── hallucination.py         # ✅ COMPLETE - AST-based detection
│   │   │
│   │   ├── dataset/                     # Dataset building
│   │   │   ├── __init__.py
│   │   │   └── builder.py               # ✅ COMPLETE - Export to JSONL/Parquet/HF
│   │   │
│   │   └── utils/                       # Utilities
│   │       └── __init__.py
│   │
│   ├── scripts/                          # CLI scripts
│   │   └── run_experiment.py            # ✅ COMPLETE - Main experiment runner
│   │
│   ├── experiments/                      # Experiment configs
│   │   └── configs/
│   │       └── gpt4_python.yaml         # ✅ COMPLETE - Example config
│   │
│   ├── tests/                            # Test suite (TODO)
│   │   ├── unit/
│   │   └── integration/
│   │
│   ├── pyproject.toml                    # ✅ COMPLETE - Dependencies
│   ├── .env.example                      # ✅ COMPLETE - Environment template
│   └── README.md                         # ✅ COMPLETE - Documentation
│
├── datasets/                             # Generated datasets (output)
│   └── [experiment_id]/
│       ├── dataset_*.jsonl
│       ├── dataset_*.parquet
│       └── metadata.json
│
└── repo_cache/                           # Cloned repositories (cache)
    └── [repo_name]/
```

## ✅ Completed Components

### 1. Core Schemas (`codemind/schemas/dataset.py`)
- `DatasetSample` - Complete dataset sample structure
- `ConversationTurn` - Single turn with traces
- `BehavioralMetrics` - Hallucination, reasoning depth, drift
- `ToolCall`, `ReasoningStep`, `RetrievedFile` - Granular tracking
- `ExperimentConfig` - Experiment configuration

### 2. Agent System
- **Base Interface** (`agents/base.py`) - Provider-agnostic abstraction
- **OpenAI Agent** (`agents/openai_agent.py`) - GPT-4 implementation with tool calling
- **Anthropic Agent** (`agents/anthropic_agent.py`) - Claude 3 with thinking extraction
- **Tool Registry** - Dynamic tool registration and execution

### 3. Orchestration (`orchestration/conversation.py`)
- Multi-turn conversation management
- Tool execution handling
- Trace collection
- Termination conditions
- Dataset sample compilation

### 4. Repository Loader (`loaders/repository.py`)
- GitHub repository cloning
- Local repository loading
- Metadata extraction (files, lines, dependencies)
- Commit handling

### 5. Task Generator (`tasks/generator.py`)
- Bug fix task templates
- Refactoring task templates
- Feature request generation
- Debugging scenarios
- Test generation tasks

### 6. File Search Tool (`tools/file_search.py`)
- Keyword search
- Vector search (placeholder)
- AST-based definition finder
- Symbol usage tracking
- File content retrieval

### 7. Behavioral Analysis (`analysis/hallucination.py`)
- AST-based hallucination detection
- Context drift detection
- Consistency analysis
- Ground truth comparison

### 8. Dataset Builder (`dataset/builder.py`)
- JSONL export
- Parquet export
- HuggingFace Datasets export
- Metadata generation
- Version tracking

### 9. CLI Runner (`scripts/run_experiment.py`)
- Experiment orchestration
- Progress logging
- Error handling
- Multi-repository support

### 10. Configuration & Setup
- `pyproject.toml` - All dependencies
- `.env.example` - Environment template
- `README.md` - Comprehensive documentation
- Example config - Ready-to-run experiment

## 🔧 What Still Needs Work

### High Priority
1. **Vector Search Implementation**
   - Integrate sentence-transformers
   - FAISS indexing
   - Semantic file retrieval

2. **Advanced Behavioral Metrics**
   - Reasoning depth scoring (use judge models)
   - Context drift with embeddings
   - NLI-based consistency detection

3. **Patch Extraction**
   - Parse code blocks from responses
   - Extract git diffs
   - Validate syntax

4. **Test Execution**
   - Run test suites
   - Capture results
   - Compare with ground truth

### Medium Priority
5. **GitHub API Integration**
   - Mine real issues
   - Fetch stars/forks
   - Download specific commits

6. **Multi-Language Support**
   - Tree-sitter for non-Python
   - JavaScript/TypeScript/Java/Go
   - Language-specific tools

7. **Local Model Support**
   - vLLM integration
   - Ollama integration
   - Custom model interface

8. **Multi-Agent Orchestration**
   - Agent collaboration patterns
   - Disagreement tracking
   - Consensus mechanisms

### Nice to Have
9. **Web Dashboard**
   - Trace visualization
   - Behavioral heatmaps
   - Leaderboard

10. **Benchmark Suite**
    - Evaluation metrics
    - Model comparison
    - Statistical analysis

## 🚀 How to Use Right Now

### 1. Installation
```bash
cd core
poetry install
cp .env.example .env
# Add your API keys to .env
```

### 2. Run Experiment
```bash
python scripts/run_experiment.py \
  --config experiments/configs/gpt4_python.yaml \
  --output-dir ./datasets \
  --verbose
```

### 3. Analyze Results
```python
import json

# Load generated dataset
with open('datasets/gpt4_python_repos_v1/dataset_*.jsonl') as f:
    samples = [json.loads(line) for line in f]

# Analyze
for s in samples:
    print(f"{s['conversation_id']}: {s['failure_type']}")
```

## 📊 Current Capabilities

✅ **You can now:**
- Run GPT-4 or Claude on any Python repository
- Generate bug fix, refactoring, and debugging tasks
- Capture full conversation traces
- Track tool usage
- Detect hallucinations (basic AST validation)
- Export to JSONL, Parquet, HuggingFace
- Track costs and tokens

⚠️ **Limitations:**
- Only Python repositories supported
- Behavioral metrics are basic (placeholders for advanced ones)
- No vector search yet (falls back to keyword)
- No real GitHub issue mining
- No test execution
- No multi-agent support

## 🎯 Next Steps to Production-Grade

1. **Week 1-2**: Implement vector search + advanced metrics
2. **Week 3-4**: Add test execution + patch validation
3. **Week 5-6**: GitHub API + real issue mining
4. **Week 7-8**: Multi-language support
5. **Week 9-10**: Dashboard + visualization
6. **Week 11-12**: Benchmark suite + paper writing

## 📝 Key Design Decisions

1. **Pydantic schemas** - Type safety, validation, serialization
2. **Provider-agnostic agents** - Swap models with config changes
3. **Tool registry pattern** - Easy to add new tools
4. **Async everywhere** - Scalable to 1000s of samples
5. **Research-first** - Captures process, not just outcomes

## 🤝 Contributing Areas

If extending this project:
- Add new agents (Gemini, Mistral, local models)
- Add new tools (code execution, git operations)
- Improve behavioral metrics (use judge models)
- Add multi-language support (tree-sitter)
- Build visualization dashboard
- Write evaluation suite

---

**Status: Core framework complete and functional. Ready for experimentation and research.**