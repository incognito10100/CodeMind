#!/usr/bin/env python3
"""
Test script to verify CodeMind package structure.

Run this to check if all imports work correctly.
"""

import sys
from pathlib import Path

# Add core directory to path
core_dir = Path(__file__).parent.parent
sys.path.insert(0, str(core_dir))

def test_imports():
    """Test all package imports"""
    
    print("Testing CodeMind package imports...\n")
    
    tests = []
    
    # Test 1: Main package
    try:
        import codemind
        print(f"✅ Main package: codemind v{codemind.__version__}")
        tests.append(True)
    except Exception as e:
        print(f"❌ Main package failed: {e}")
        tests.append(False)
    
    # Test 2: Schemas
    try:
        from codemind.schemas import DatasetSample, TaskType
        print("✅ Schemas: DatasetSample, TaskType")
        tests.append(True)
    except Exception as e:
        print(f"❌ Schemas failed: {e}")
        tests.append(False)
    
    # Test 3: Agents
    try:
        from codemind.agents import OpenAIAgent, AnthropicAgent, ToolRegistry
        print("✅ Agents: OpenAIAgent, AnthropicAgent, ToolRegistry")
        tests.append(True)
    except Exception as e:
        print(f"❌ Agents failed: {e}")
        tests.append(False)
    
    # Test 4: Orchestration
    try:
        from codemind.orchestration import ConversationOrchestrator
        print("✅ Orchestration: ConversationOrchestrator")
        tests.append(True)
    except Exception as e:
        print(f"❌ Orchestration failed: {e}")
        tests.append(False)
    
    # Test 5: Loaders
    try:
        from codemind.loaders import RepositoryLoader
        print("✅ Loaders: RepositoryLoader")
        tests.append(True)
    except Exception as e:
        print(f"❌ Loaders failed: {e}")
        tests.append(False)
    
    # Test 6: Tasks
    try:
        from codemind.tasks import TaskGenerator
        print("✅ Tasks: TaskGenerator")
        tests.append(True)
    except Exception as e:
        print(f"❌ Tasks failed: {e}")
        tests.append(False)
    
    # Test 7: Tools
    try:
        from codemind.tools.file_search import FileSearchTool
        print("✅ Tools: FileSearchTool")
        tests.append(True)
    except Exception as e:
        print(f"❌ Tools failed: {e}")
        tests.append(False)
    
    # Test 8: Analysis
    try:
        from codemind.analysis import HallucinationDetector
        print("✅ Analysis: HallucinationDetector")
        tests.append(True)
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        tests.append(False)
    
    # Test 9: Dataset
    try:
        from codemind.dataset import DatasetBuilder
        print("✅ Dataset: DatasetBuilder")
        tests.append(True)
    except Exception as e:
        print(f"❌ Dataset failed: {e}")
        tests.append(False)
    
    # Summary
    print(f"\n{'='*50}")
    passed = sum(tests)
    total = len(tests)
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All imports working! Package structure is correct.")
        return 0
    else:
        print("⚠️  Some imports failed. Check errors above.")
        return 1


def test_class_creation():
    """Test creating instances of key classes"""
    
    print(f"\n{'='*50}")
    print("Testing class instantiation...\n")
    
    try:
        from codemind.schemas import TaskType, ExperimentConfig
        
        # Test creating an experiment config
        config = ExperimentConfig(
            experiment_id="test_exp",
            description="Test experiment",
            repositories=["https://github.com/test/repo"],
            max_repos=1,
            tasks_per_repo=5,
            task_types=[TaskType.BUG_FIX],
            model_provider="openai",
            model_name="gpt-4",
        )
        
        print(f"✅ Created ExperimentConfig: {config.experiment_id}")
        print(f"   - Task types: {[t.value for t in config.task_types]}")
        print(f"   - Model: {config.model_provider}/{config.model_name}")
        
        return True
        
    except Exception as e:
        print(f"❌ Class creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("CodeMind Package Structure Test")
    print("=" * 50)
    print()
    
    # Run import tests
    exit_code = test_imports()
    
    # Run class creation test
    if exit_code == 0:
        test_class_creation()
    
    print()
    sys.exit(exit_code)