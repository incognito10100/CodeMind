# CodeMind Package Structure - Complete Guide

## 📂 Where Everything Goes

```
reasontrace-se/
└── core/                                    # THIS is the root directory
    ├── codemind/                           # ⭐ MAIN PACKAGE (this is where __init__.py goes)
    │   ├── __init__.py                     # ✅ Main package exports
    │   │
    │   ├── schemas/                        # Data structures
    │   │   ├── __init__.py                # ✅ Schema exports
    │   │   └── dataset.py                 # ✅ Core schemas
    │   │
    │   ├── agents/                         # LLM agents
    │   │   ├── __init__.py                # ✅ Agent exports
    │   │   ├── base.py                    # ✅ Base interface
    │   │   ├── openai_agent.py            # ✅ OpenAI implementation
    │   │   └── anthropic_agent.py         # ✅ Anthropic implementation
    │   │
    │   ├── orchestration/                  # Conversation management
    │   │   ├── __init__.py                # ✅ Orchestration exports
    │   │   └── conversation.py            # ✅ Multi-turn orchestrator
    │   │
    │   ├── loaders/                        # Repository loading
    │   │   ├── __init__.py                # ✅ Loader exports
    │   │   └── repository.py              # ✅ GitHub/local loader
    │   │
    │   ├── tasks/                          # Task generation
    │   │   ├── __init__.py                # ✅ Task exports
    │   │   └── generator.py               # ✅ Bug/refactor tasks
    │   │
    │   ├── tools/                          # Agent tools
    │   │   ├── __init__.py                # ✅ Tool exports
    │   │   └── file_search.py             # ✅ Search tool
    │   │
    │   ├── analysis/                       # Behavioral analysis
    │   │   ├── __init__.py                # ✅ Analysis exports
    │   │   └── hallucination.py           # ✅ Detection modules
    │   │
    │   ├── dataset/                        # Dataset export
    │   │   ├── __init__.py                # ✅ Dataset exports
    │   │   └── builder.py                 # ✅ JSONL/Parquet/HF
    │   │
    │   └── utils/                          # Utilities
    │       └── __init__.py                # Empty for now
    │
    ├── scripts/                            # CLI scripts
    │   └── run_experiment.py              # ✅ Main runner
    │
    ├── experiments/                        # Experiment configs
    │   └── configs/
    │       └── gpt4_python.yaml           # ✅ Example config
    │
    ├── pyproject.toml                      # ✅ Dependencies
    ├── .env.example                        # ✅ Environment vars
    └── README.md                           # ✅ Documentation
```

---

## 🎯 Key Locations

### Main Package Init
**Location:** `/home/claude/reasontrace-se/core/codemind/__init__.py`

**Purpose:** Main entry point for the package. When you do:
```python
import codemind
```
Python looks here first.

**Content:** Exports all public APIs so users can do:
```python
from codemind import OpenAIAgent, DatasetSample
```

---

### Subpackage Inits
Each subdirectory under `codemind/` has its own `__init__.py`:

- `codemind/agents/__init__.py` - Agent exports
- `codemind/schemas/__init__.py` - Schema exports
- `codemind/tasks/__init__.py` - Task exports
- etc.

**Purpose:** Makes each subdirectory a Python package and controls what gets exported.

---

## ✅ How to Verify It Works

### Test 1: Check Package Structure
```bash
cd /home/claude/reasontrace-se/core

# Should see the codemind package
ls -la codemind/

# Should see __init__.py in main package
cat codemind/__init__.py

# Should see all subpackages
ls -la codemind/*/
```

### Test 2: Import Test
```bash
cd /home/claude/reasontrace-se/core

# Start Python
python3

# Try imports
>>> import codemind
>>> print(codemind.__version__)
0.1.0

>>> from codemind import OpenAIAgent
>>> print(OpenAIAgent)
<class 'codemind.agents.openai_agent.OpenAIAgent'>

>>> from codemind.schemas import DatasetSample
>>> print(DatasetSample)
<class 'codemind.schemas.dataset.DatasetSample'>
```

---

## 🐛 Common Issues

### Issue 1: "ModuleNotFoundError: No module named 'codemind'"

**Cause:** Not in the right directory or package not installed

**Fix:**
```bash
# Option 1: Run from core/ directory
cd /home/claude/reasontrace-se/core
python scripts/run_experiment.py

# Option 2: Install package in editable mode
cd /home/claude/reasontrace-se/core
pip install -e .
```

### Issue 2: "ImportError: cannot import name 'X'"

**Cause:** Missing __init__.py or wrong export

**Fix:** Check that the class is:
1. Defined in the module
2. Exported in `__init__.py`

Example:
```python
# codemind/agents/__init__.py must have:
from codemind.agents.openai_agent import OpenAIAgent

__all__ = ["OpenAIAgent"]
```

### Issue 3: "Empty __init__.py file"

**Cause:** File exists but has no content

**Fix:** Already done! All __init__.py files now have proper exports.

---

## 📝 Package Import Hierarchy

```
User imports codemind
    ↓
codemind/__init__.py (main package)
    ↓
Imports from subpackages:
    - codemind/agents/__init__.py
    - codemind/schemas/__init__.py
    - etc.
        ↓
    Each subpackage imports from modules:
        - codemind/agents/openai_agent.py
        - codemind/schemas/dataset.py
        - etc.
```

---

## 🎓 Python Package Basics

### What is `__init__.py`?
- Makes a directory a Python package
- Controls what gets imported
- Can be empty (but better to have exports)

### What is `__all__`?
```python
__all__ = ["OpenAIAgent", "AnthropicAgent"]
```
- Defines public API
- Controls `from codemind import *`
- Documents what's meant to be used

### Package vs Module
- **Package:** Directory with `__init__.py` (e.g., `codemind/`)
- **Module:** Single Python file (e.g., `dataset.py`)

---

## ✅ Current Status

All `__init__.py` files are now created and properly configured:

- ✅ Main package: `codemind/__init__.py`
- ✅ Agents: `codemind/agents/__init__.py`
- ✅ Schemas: `codemind/schemas/__init__.py`
- ✅ Loaders: `codemind/loaders/__init__.py`
- ✅ Tasks: `codemind/tasks/__init__.py`
- ✅ Tools: `codemind/tools/__init__.py`
- ✅ Analysis: `codemind/analysis/__init__.py`
- ✅ Dataset: `codemind/dataset/__init__.py`
- ✅ Orchestration: `codemind/orchestration/__init__.py`

**You can now import from codemind!**