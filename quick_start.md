# CodeMind - Quick Start Guide

## ✅ Package Structure is Now Fixed!

All `__init__.py` files are in place and the package structure is correct.

---

## 📍 Package Location

**Main Package:** `/home/claude/reasontrace-se/core/codemind/`

This is the root of the CodeMind package.

---

## 🚀 Installation Steps

### Step 1: Navigate to Project
```bash
cd /home/claude/reasontrace-se/core
```

### Step 2: Install Dependencies

**Option A: Using pip (if you have Python 3.10+)**
```bash
pip install pydantic openai anthropic loguru click rich pyyaml gitpython
```

**Option B: Using poetry (recommended)**
```bash
# Install poetry if you don't have it
curl -sSL https://install.python-poetry.org | python3 -

# Install project dependencies
poetry install
```

### Step 3: Set Up Environment
```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your API keys
nano .env  # or use your preferred editor
```

Add your keys:
```
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
```

### Step 4: Verify Installation
```bash
python3 scripts/test_package.py
```

You should see:
```
✅ Main package: codemind v0.1.0
✅ Schemas: DatasetSample, TaskType
✅ Agents: OpenAI Agent, AnthropicAgent, ToolRegistry
...
🎉 All imports working! Package structure is correct.
```

---

## 📦 What's Included

### Core Modules
- ✅ **Schemas** - Pydantic data models (`codemind/schemas/`)
- ✅ **Agents** - OpenAI & Anthropic implementations (`codemind/agents/`)
- ✅ **Orchestration** - Multi-turn conversations (`codemind/orchestration/`)
- ✅ **Loaders** - Repository loading (`codemind/loaders/`)
- ✅ **Tasks** - Task generation (`codemind/tasks/`)
- ✅ **Tools** - File search tools (`codemind/tools/`)
- ✅ **Analysis** - Hallucination detection (`codemind/analysis/`)
- ✅ **Dataset** - Export to JSONL/Parquet/HF (`codemind/dataset/`)

### Scripts
- ✅ **run_experiment.py** - Main CLI runner
- ✅ **test_package.py** - Package verification

### Configuration
- ✅ **pyproject.toml** - Dependencies
- ✅ **.env.example** - Environment template
- ✅ **experiments/configs/** - Example configs

---

## 🎯 Usage

### Example 1: Create an Agent
```python
from codemind import OpenAIAgent

agent = OpenAIAgent(
    model_name="gpt-4-turbo-preview",
    temperature=0.7,
)

print(f"Agent created: {agent.model_name}")
```

### Example 2: Create Dataset Schema
```python
from codemind.schemas import DatasetSample, TaskType

sample = DatasetSample(
    conversation_id="test_001",
    experiment_id="exp_1",
    task_type=TaskType.BUG_FIX,
    # ... other fields
)

print(f"Sample ID: {sample.conversation_id}")
```

### Example 3: Run Full Experiment
```bash
python scripts/run_experiment.py \
  --config experiments/configs/gpt4_python.yaml \
  --output-dir ./datasets \
  --verbose
```

---

## 🔧 Troubleshooting

### Issue: "No module named 'codemind'"

**Solution:**
```bash
# Make sure you're in the core directory
cd /home/claude/reasontrace-se/core

# Check Python path
python3 -c "import sys; print(sys.path)"

# The current directory should be in the path
```

### Issue: "No module named 'pydantic'"

**Solution:**
```bash
# Install dependencies
pip install pydantic openai anthropic loguru

# Or use poetry
poetry install
```

### Issue: "ImportError: cannot import name 'X'"

**Solution:**
Check that all files are in the right place:
```bash
ls -la codemind/schemas/dataset.py
ls -la codemind/agents/openai_agent.py
ls -la codemind/orchestration/conversation.py
```

All should exist.

---

## ✅ Verification Checklist

- [ ] Navigated to `/home/claude/reasontrace-se/core`
- [ ] Installed dependencies (pip or poetry)
- [ ] Created `.env` file with API keys
- [ ] Ran `python3 scripts/test_package.py` successfully
- [ ] All imports working

Once all checkboxes are ticked, you're ready to run experiments!

---

## 📚 Next Steps

1. **Test with a simple experiment:**
   ```bash
   # Edit the config to use a local test repo
   nano experiments/configs/gpt4_python.yaml
   
   # Run it
   python scripts/run_experiment.py --config experiments/configs/gpt4_python.yaml
   ```

2. **Explore the codebase:**
   - Read `ARCHITECTURE.md` for technical details
   - Check `README.md` for full documentation
   - Look at example configs in `experiments/configs/`

3. **Generate your first dataset:**
   - Point to your own repository
   - Configure tasks
   - Run the experiment
   - Analyze the output

---

**Package structure is complete and ready to use!** 🎉