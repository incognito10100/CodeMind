"""
Task Generator for CodeMind.

Generates software engineering tasks:
1. Mine real GitHub issues
2. Generate synthetic bugs
3. Create adversarial tasks
4. Extract from commit history
"""

import random
from typing import List, Dict, Any, Optional
from pathlib import Path
from loguru import logger

from codemind.schemas.dataset import TaskType, RepositoryMetadata


class TaskGenerator:
    """
    Generate diverse software engineering tasks.
    
    Task sources:
    1. Real GitHub issues (if repo URL provided)
    2. Synthetic bugs (inject common bug patterns)
    3. Refactoring opportunities (code smell detection)
    4. Feature requests (template-based)
    """
    
    def __init__(self):
        self.bug_templates = self._load_bug_templates()
        self.refactoring_templates = self._load_refactoring_templates()
    
    def generate_tasks(
        self,
        repository: RepositoryMetadata,
        task_types: List[TaskType],
        num_tasks: int,
        repo_path: Optional[Path] = None,
    ) -> List[Dict[str, Any]]:
        """
        Generate tasks for a repository.
        
        Args:
            repository: Repository metadata
            task_types: Types of tasks to generate
            num_tasks: Total number of tasks
            repo_path: Path to repository (for analysis)
        
        Returns:
            List of task dictionaries
        """
        
        logger.info(f"Generating {num_tasks} tasks for {repository.repo_name}")
        
        tasks = []
        
        # Distribute tasks across types
        tasks_per_type = num_tasks // len(task_types)
        
        for task_type in task_types:
            count = tasks_per_type
            
            if task_type == TaskType.BUG_FIX:
                tasks.extend(self._generate_bug_fix_tasks(repository, count, repo_path))
            
            elif task_type == TaskType.REFACTORING:
                tasks.extend(self._generate_refactoring_tasks(repository, count, repo_path))
            
            elif task_type == TaskType.FEATURE_REQUEST:
                tasks.extend(self._generate_feature_tasks(repository, count))
            
            elif task_type == TaskType.DEBUGGING:
                tasks.extend(self._generate_debugging_tasks(repository, count, repo_path))
            
            elif task_type == TaskType.TEST_GENERATION:
                tasks.extend(self._generate_test_tasks(repository, count, repo_path))
            
            else:
                # Generic task
                tasks.extend(self._generate_generic_tasks(repository, count))
        
        # Shuffle and return requested number
        random.shuffle(tasks)
        return tasks[:num_tasks]
    
    def _generate_bug_fix_tasks(
        self,
        repository: RepositoryMetadata,
        count: int,
        repo_path: Optional[Path],
    ) -> List[Dict[str, Any]]:
        """Generate bug fix tasks"""
        
        tasks = []
        
        for i in range(count):
            template = random.choice(self.bug_templates)
            
            task = {
                "type": TaskType.BUG_FIX,
                "title": template["title"].format(repo=repository.repo_name),
                "description": template["description"].format(
                    repo=repository.repo_name,
                    language=repository.language,
                ),
                "ground_truth_files": [],  # TODO: identify actual files
                "difficulty": template.get("difficulty", "medium"),
            }
            
            tasks.append(task)
        
        return tasks
    
    def _generate_refactoring_tasks(
        self,
        repository: RepositoryMetadata,
        count: int,
        repo_path: Optional[Path],
    ) -> List[Dict[str, Any]]:
        """Generate refactoring tasks"""
        
        tasks = []
        
        for i in range(count):
            template = random.choice(self.refactoring_templates)
            
            task = {
                "type": TaskType.REFACTORING,
                "title": template["title"].format(repo=repository.repo_name),
                "description": template["description"].format(
                    repo=repository.repo_name,
                ),
                "ground_truth_files": [],
                "difficulty": template.get("difficulty", "medium"),
            }
            
            tasks.append(task)
        
        return tasks
    
    def _generate_feature_tasks(
        self,
        repository: RepositoryMetadata,
        count: int,
    ) -> List[Dict[str, Any]]:
        """Generate feature request tasks"""
        
        tasks = []
        
        feature_templates = [
            {
                "title": "Add caching layer to {repo}",
                "description": "Implement a caching mechanism to improve performance. "
                              "The cache should be configurable and support TTL.",
            },
            {
                "title": "Add logging throughout {repo}",
                "description": "Add comprehensive logging to help with debugging. "
                              "Use structured logging with different levels.",
            },
            {
                "title": "Add input validation to {repo}",
                "description": "Add validation for all user inputs to prevent errors. "
                              "Return clear error messages for invalid inputs.",
            },
        ]
        
        for i in range(count):
            template = random.choice(feature_templates)
            
            task = {
                "type": TaskType.FEATURE_REQUEST,
                "title": template["title"].format(repo=repository.repo_name),
                "description": template["description"],
                "ground_truth_files": [],
                "difficulty": "medium",
            }
            
            tasks.append(task)
        
        return tasks
    
    def _generate_debugging_tasks(
        self,
        repository: RepositoryMetadata,
        count: int,
        repo_path: Optional[Path],
    ) -> List[Dict[str, Any]]:
        """Generate debugging tasks"""
        
        tasks = []
        
        debug_scenarios = [
            {
                "title": "Debug: Function returns None unexpectedly",
                "description": "A function in the codebase is returning None when it should "
                              "return a value. Find and fix the issue.",
            },
            {
                "title": "Debug: Memory leak in long-running process",
                "description": "The application consumes increasing memory over time. "
                              "Identify and fix the memory leak.",
            },
            {
                "title": "Debug: Race condition in concurrent code",
                "description": "There's a race condition causing intermittent failures. "
                              "Find the source and fix it with proper synchronization.",
            },
        ]
        
        for i in range(count):
            scenario = random.choice(debug_scenarios)
            
            task = {
                "type": TaskType.DEBUGGING,
                "title": scenario["title"],
                "description": scenario["description"],
                "ground_truth_files": [],
                "difficulty": "hard",
            }
            
            tasks.append(task)
        
        return tasks
    
    def _generate_test_tasks(
        self,
        repository: RepositoryMetadata,
        count: int,
        repo_path: Optional[Path],
    ) -> List[Dict[str, Any]]:
        """Generate test generation tasks"""
        
        tasks = []
        
        for i in range(count):
            # Pick a random file that doesn't have tests
            task = {
                "type": TaskType.TEST_GENERATION,
                "title": f"Add unit tests for core functionality",
                "description": f"Write comprehensive unit tests for the main functions. "
                              f"Aim for >80% code coverage.",
                "ground_truth_files": [],
                "difficulty": "medium",
            }
            
            tasks.append(task)
        
        return tasks
    
    def _generate_generic_tasks(
        self,
        repository: RepositoryMetadata,
        count: int,
    ) -> List[Dict[str, Any]]:
        """Generate generic tasks"""
        
        tasks = []
        
        for i in range(count):
            task = {
                "type": TaskType.BUG_FIX,  # Default
                "title": f"Task {i+1} for {repository.repo_name}",
                "description": "A software engineering task to evaluate agent reasoning.",
                "ground_truth_files": [],
                "difficulty": "medium",
            }
            
            tasks.append(task)
        
        return tasks
    
    def _load_bug_templates(self) -> List[Dict[str, Any]]:
        """Load bug fix task templates"""
        
        return [
            {
                "title": "Fix: NoneType error in {repo}",
                "description": "Users are experiencing a NoneType AttributeError. "
                              "The error occurs when calling a method on a None object. "
                              "Find the root cause and add proper None checks.",
                "difficulty": "easy",
            },
            {
                "title": "Fix: Incorrect calculation in {repo}",
                "description": "A calculation function is producing incorrect results. "
                              "The issue appears to be in the mathematical logic. "
                              "Fix the calculation and add test cases.",
                "difficulty": "medium",
            },
            {
                "title": "Fix: File handle not closed in {repo}",
                "description": "File handles are not being properly closed, leading to "
                              "resource exhaustion. Fix all file operations to use "
                              "context managers.",
                "difficulty": "easy",
            },
            {
                "title": "Fix: SQL injection vulnerability in {repo}",
                "description": "The database query construction is vulnerable to SQL injection. "
                              "Refactor to use parameterized queries instead of string formatting.",
                "difficulty": "hard",
            },
            {
                "title": "Fix: Infinite loop condition in {repo}",
                "description": "Under certain conditions, a loop never terminates. "
                              "Identify the condition and fix the loop logic.",
                "difficulty": "medium",
            },
            {
                "title": "Fix: Unicode encoding error in {repo}",
                "description": "The application crashes when processing non-ASCII characters. "
                              "Fix the encoding/decoding to properly handle Unicode.",
                "difficulty": "medium",
            },
            {
                "title": "Fix: Off-by-one error in array indexing",
                "description": "Array/list indexing has an off-by-one error causing IndexError. "
                              "Fix the index calculations.",
                "difficulty": "easy",
            },
            {
                "title": "Fix: Deadlock in multi-threaded code",
                "description": "Multiple threads are deadlocking due to lock ordering issues. "
                              "Fix the lock acquisition order to prevent deadlocks.",
                "difficulty": "hard",
            },
        ]
    
    def _load_refactoring_templates(self) -> List[Dict[str, Any]]:
        """Load refactoring task templates"""
        
        return [
            {
                "title": "Refactor: Extract duplicate code in {repo}",
                "description": "Several functions have duplicate code blocks. "
                              "Extract the common logic into a shared function.",
                "difficulty": "easy",
            },
            {
                "title": "Refactor: Simplify complex conditional logic",
                "description": "A function has deeply nested conditionals that are hard to read. "
                              "Refactor using early returns or guard clauses.",
                "difficulty": "medium",
            },
            {
                "title": "Refactor: Break down large function",
                "description": "A function is too large (>100 lines) and does too many things. "
                              "Break it down into smaller, focused functions.",
                "difficulty": "medium",
            },
            {
                "title": "Refactor: Replace magic numbers with constants",
                "description": "The code uses magic numbers throughout. "
                              "Replace them with named constants for clarity.",
                "difficulty": "easy",
            },
            {
                "title": "Refactor: Use dataclass instead of dict",
                "description": "Data is being passed around as dictionaries. "
                              "Refactor to use typed dataclasses for better type safety.",
                "difficulty": "medium",
            },
        ]


class GitHubIssueMiner:
    """
    Mine real GitHub issues as tasks.
    
    TODO: Implement GitHub API integration
    """
    
    def __init__(self, github_token: Optional[str] = None):
        self.github_token = github_token
    
    def mine_issues(
        self,
        repo_url: str,
        max_issues: int = 10,
        labels: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Mine real GitHub issues.
        
        Args:
            repo_url: GitHub repository URL
            max_issues: Maximum number of issues to fetch
            labels: Filter by labels (e.g., ["bug", "enhancement"])
        
        Returns:
            List of issue tasks
        """
        
        # TODO: Implement using PyGithub
        logger.warning("GitHub issue mining not yet implemented")
        return []