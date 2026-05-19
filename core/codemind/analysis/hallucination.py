"""
Hallucination Detection for CodeMind.

This module detects when agents hallucinate:
- Non-existent functions
- Non-existent classes
- Non-existent variables
- Non-existent imports
- Invalid API calls

Core research contribution: AST-based behavioral analysis.
"""

import ast
from typing import List, Set, Dict, Any, Tuple
from pathlib import Path
from loguru import logger


class HallucinationDetector:
    """
    Detect hallucinated code entities using AST analysis.
    
    Strategy:
    1. Parse repository to build ground truth (all real functions/classes)
    2. Parse agent's code to find referenced entities
    3. Flag entities that don't exist in ground truth
    
    This is a key differentiator from outcome-only benchmarks.
    """
    
    def __init__(self):
        self.ground_truth: Dict[str, Set[str]] = {
            "functions": set(),
            "classes": set(),
            "variables": set(),
            "modules": set(),
        }
    
    def build_ground_truth(self, repository_path: Path):
        """
        Parse repository and extract all real entities.
        
        This builds our "reality" - what actually exists in the codebase.
        """
        logger.info(f"Building ground truth from {repository_path}")
        
        python_files = list(repository_path.rglob("*.py"))
        
        for file_path in python_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    code = f.read()
                
                tree = ast.parse(code, filename=str(file_path))
                
                # Extract all definitions
                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef):
                        self.ground_truth["functions"].add(node.name)
                    
                    elif isinstance(node, ast.ClassDef):
                        self.ground_truth["classes"].add(node.name)
                        
                        # Add class methods
                        for item in node.body:
                            if isinstance(item, ast.FunctionDef):
                                method_name = f"{node.name}.{item.name}"
                                self.ground_truth["functions"].add(method_name)
                    
                    elif isinstance(node, ast.Assign):
                        for target in node.targets:
                            if isinstance(target, ast.Name):
                                self.ground_truth["variables"].add(target.id)
                    
                    elif isinstance(node, (ast.Import, ast.ImportFrom)):
                        if isinstance(node, ast.Import):
                            for alias in node.names:
                                self.ground_truth["modules"].add(alias.name)
                        else:
                            if node.module:
                                self.ground_truth["modules"].add(node.module)
                
            except Exception as e:
                logger.warning(f"Failed to parse {file_path}: {e}")
                continue
        
        logger.info(f"Ground truth built: "
                   f"{len(self.ground_truth['functions'])} functions, "
                   f"{len(self.ground_truth['classes'])} classes")
    
    def detect_hallucinations(
        self,
        agent_code: str,
        language: str = "python",
    ) -> Tuple[float, List[str]]:
        """
        Detect hallucinated entities in agent's generated code.
        
        Returns:
            (hallucination_score, list_of_hallucinated_entities)
            
            hallucination_score: 0.0 (no hallucinations) to 1.0 (severe)
        """
        
        if language != "python":
            # TODO: support other languages via tree-sitter
            logger.warning(f"Language {language} not yet supported")
            return 0.0, []
        
        try:
            tree = ast.parse(agent_code)
        except SyntaxError:
            # Invalid syntax is not a hallucination, it's a different error
            return 0.0, []
        
        hallucinated = []
        total_references = 0
        
        # Find all function/class references
        for node in ast.walk(tree):
            # Function calls
            if isinstance(node, ast.Call):
                total_references += 1
                func_name = self._extract_call_name(node)
                
                if func_name and not self._exists_in_ground_truth(func_name, "functions"):
                    # Check if it's a builtin
                    if not self._is_builtin(func_name):
                        hallucinated.append(f"function:{func_name}")
            
            # Class instantiation
            elif isinstance(node, ast.Name):
                # Could be a class reference
                if node.id and node.id[0].isupper():  # Class naming convention
                    total_references += 1
                    if not self._exists_in_ground_truth(node.id, "classes"):
                        if not self._is_builtin(node.id):
                            hallucinated.append(f"class:{node.id}")
            
            # Attribute access (e.g., obj.method())
            elif isinstance(node, ast.Attribute):
                total_references += 1
                attr_name = node.attr
                
                # Try to resolve full path
                if isinstance(node.value, ast.Name):
                    full_name = f"{node.value.id}.{attr_name}"
                    if not self._exists_in_ground_truth(full_name, "functions"):
                        if not self._is_builtin(attr_name):
                            hallucinated.append(f"method:{full_name}")
        
        # Calculate hallucination score
        if total_references == 0:
            score = 0.0
        else:
            score = len(hallucinated) / total_references
        
        # Deduplicate hallucinations
        hallucinated = list(set(hallucinated))
        
        logger.info(f"Detected {len(hallucinated)} hallucinations "
                   f"out of {total_references} references (score: {score:.2f})")
        
        return score, hallucinated
    
    def _extract_call_name(self, call_node: ast.Call) -> str:
        """Extract function name from Call node"""
        if isinstance(call_node.func, ast.Name):
            return call_node.func.id
        elif isinstance(call_node.func, ast.Attribute):
            # Handle obj.method() calls
            parts = []
            node = call_node.func
            while isinstance(node, ast.Attribute):
                parts.append(node.attr)
                node = node.value
            if isinstance(node, ast.Name):
                parts.append(node.id)
            return ".".join(reversed(parts))
        return ""
    
    def _exists_in_ground_truth(self, name: str, entity_type: str) -> bool:
        """Check if entity exists in ground truth"""
        
        # Direct match
        if name in self.ground_truth[entity_type]:
            return True
        
        # Partial match for methods (e.g., "method_name" might be in multiple classes)
        if entity_type == "functions":
            for gt_name in self.ground_truth["functions"]:
                if name in gt_name or gt_name.endswith(f".{name}"):
                    return True
        
        return False
    
    def _is_builtin(self, name: str) -> bool:
        """Check if name is a Python builtin"""
        
        builtins = {
            # Common builtins
            "print", "len", "str", "int", "float", "list", "dict", "set", "tuple",
            "open", "range", "enumerate", "zip", "map", "filter", "sum", "max", "min",
            "abs", "all", "any", "bool", "bytes", "chr", "ord", "sorted", "reversed",
            
            # Common stdlib
            "os", "sys", "json", "time", "datetime", "re", "math", "random",
            "Path", "OrderedDict", "defaultdict", "Counter",
            
            # Exception types
            "Exception", "ValueError", "TypeError", "KeyError", "IndexError",
            "AttributeError", "RuntimeError", "NotImplementedError",
        }
        
        return name in builtins


class ContextDriftDetector:
    """
    Detect when agent drifts away from the original task.
    
    Strategy:
    1. Embed original task description
    2. Embed each reasoning step
    3. Measure cosine distance from original task
    4. Flag when drift exceeds threshold
    """
    
    def __init__(self, drift_threshold: float = 0.7):
        self.drift_threshold = drift_threshold
        # TODO: integrate sentence-transformers for embeddings
    
    def detect_drift(
        self,
        original_task: str,
        reasoning_steps: List[str],
    ) -> Tuple[float, List[int]]:
        """
        Detect context drift in reasoning trajectory.
        
        Returns:
            (drift_score, list_of_drift_indices)
        """
        
        # TODO: Implement embedding-based drift detection
        # For now, use simple heuristic
        
        drift_indices = []
        max_drift = 0.0
        
        # Simple heuristic: check if key task terms appear in reasoning
        task_keywords = set(original_task.lower().split())
        
        for idx, step in enumerate(reasoning_steps):
            step_keywords = set(step.lower().split())
            overlap = len(task_keywords & step_keywords)
            
            if overlap == 0:
                # No overlap with original task
                drift_indices.append(idx)
                max_drift = max(max_drift, 1.0)
        
        drift_score = max_drift
        
        return drift_score, drift_indices


class ConsistencyAnalyzer:
    """
    Detect contradictions in agent's reasoning and outputs.
    
    Strategy:
    1. Extract claims from reasoning steps
    2. Check for logical contradictions
    3. Check for code contradictions (e.g., imports module then calls different one)
    """
    
    def analyze_consistency(
        self,
        reasoning_steps: List[str],
        code_outputs: List[str],
    ) -> Tuple[float, int]:
        """
        Analyze consistency of reasoning and outputs.
        
        Returns:
            (consistency_score, contradictions_count)
        """
        
        # TODO: Implement NLI-based contradiction detection
        # Use entailment models to detect contradictions
        
        contradictions = 0
        
        # Simple heuristic: check for negation patterns
        for i in range(len(reasoning_steps) - 1):
            step1 = reasoning_steps[i].lower()
            step2 = reasoning_steps[i + 1].lower()
            
            # Look for contradiction markers
            if "should" in step1 and "should not" in step2:
                contradictions += 1
            elif "need to" in step1 and "don't need" in step2:
                contradictions += 1
        
        consistency_score = 1.0 - (contradictions / max(len(reasoning_steps), 1))
        
        return consistency_score, contradictions