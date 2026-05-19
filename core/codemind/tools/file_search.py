"""
File Search Tool for CodeMind.

Provides agents with:
- Vector similarity search
- Keyword search
- AST-based search (find classes/functions)
- Dependency-based search (find imports)
"""

from typing import List, Dict, Any, Optional
from pathlib import Path
import re
from loguru import logger


class FileSearchTool:
    """
    Multi-modal file search for agent code navigation.
    
    Search strategies:
    1. Vector search (semantic similarity)
    2. Keyword search (regex patterns)
    3. AST search (find definitions)
    4. Dependency search (find usage)
    """
    
    def __init__(self, repository_path: Path):
        self.repository_path = repository_path
        self.file_cache: Dict[str, str] = {}
        self._load_repository()
    
    def _load_repository(self):
        """Load all files into memory for fast search"""
        logger.info(f"Loading repository from {self.repository_path}")
        
        python_files = list(self.repository_path.rglob("*.py"))
        
        for file_path in python_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                relative_path = str(file_path.relative_to(self.repository_path))
                self.file_cache[relative_path] = content
                
            except Exception as e:
                logger.warning(f"Failed to load {file_path}: {e}")
        
        logger.info(f"Loaded {len(self.file_cache)} files")
    
    async def search_by_keyword(
        self,
        query: str,
        top_k: int = 5,
        file_pattern: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search files by keyword/regex pattern.
        
        Args:
            query: Search term or regex pattern
            top_k: Number of results to return
            file_pattern: Optional glob pattern to filter files
        
        Returns:
            List of {file_path, line_number, context, relevance_score}
        """
        
        results = []
        
        for file_path, content in self.file_cache.items():
            # Skip if doesn't match file pattern
            if file_pattern and not Path(file_path).match(file_pattern):
                continue
            
            # Search in content
            lines = content.split('\n')
            for line_num, line in enumerate(lines, start=1):
                if query.lower() in line.lower():
                    # Get surrounding context
                    start = max(0, line_num - 3)
                    end = min(len(lines), line_num + 3)
                    context = '\n'.join(lines[start:end])
                    
                    results.append({
                        "file_path": file_path,
                        "line_number": line_num,
                        "context": context,
                        "relevance_score": 1.0,  # TODO: proper scoring
                    })
        
        # Sort by relevance and return top_k
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        return results[:top_k]
    
    async def search_by_vector(
        self,
        query: str,
        top_k: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Semantic search using embeddings.
        
        TODO: Implement with sentence-transformers + FAISS
        """
        
        # For now, fall back to keyword search
        logger.warning("Vector search not yet implemented, using keyword search")
        return await self.search_by_keyword(query, top_k)
    
    async def find_definition(
        self,
        symbol_name: str,
        symbol_type: str = "any",  # function, class, variable
    ) -> Optional[Dict[str, Any]]:
        """
        Find where a symbol is defined using AST.
        
        Args:
            symbol_name: Name of function/class/variable
            symbol_type: Type of symbol to search for
        
        Returns:
            {file_path, line_number, definition_code}
        """
        
        import ast
        
        for file_path, content in self.file_cache.items():
            try:
                tree = ast.parse(content)
                
                for node in ast.walk(tree):
                    match = False
                    
                    if symbol_type in ["function", "any"] and isinstance(node, ast.FunctionDef):
                        if node.name == symbol_name:
                            match = True
                    
                    elif symbol_type in ["class", "any"] and isinstance(node, ast.ClassDef):
                        if node.name == symbol_name:
                            match = True
                    
                    if match:
                        # Extract source code
                        lines = content.split('\n')
                        start_line = node.lineno
                        end_line = node.end_lineno or start_line
                        
                        definition = '\n'.join(lines[start_line-1:end_line])
                        
                        return {
                            "file_path": file_path,
                            "line_number": start_line,
                            "definition_code": definition,
                        }
            
            except Exception:
                continue
        
        return None
    
    async def find_usages(
        self,
        symbol_name: str,
        top_k: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Find all usages of a symbol.
        
        Useful for understanding how a function/class is used.
        """
        
        # Simple regex-based search for now
        # TODO: Use AST for precise usage tracking
        
        return await self.search_by_keyword(
            query=f"\\b{symbol_name}\\b",  # Word boundary
            top_k=top_k,
        )
    
    async def get_file_content(
        self,
        file_path: str,
        start_line: Optional[int] = None,
        end_line: Optional[int] = None,
    ) -> str:
        """
        Get content of a specific file.
        
        Args:
            file_path: Relative path to file
            start_line: Optional start line (1-indexed)
            end_line: Optional end line (1-indexed)
        """
        
        if file_path not in self.file_cache:
            return f"Error: File {file_path} not found"
        
        content = self.file_cache[file_path]
        
        if start_line is not None or end_line is not None:
            lines = content.split('\n')
            start = (start_line or 1) - 1
            end = (end_line or len(lines))
            content = '\n'.join(lines[start:end])
        
        return content


# Tool definition for OpenAI function calling
FILE_SEARCH_TOOL_DEFINITION = {
    "type": "function",
    "function": {
        "name": "search_files",
        "description": "Search for files in the repository by keyword or semantic meaning",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query (e.g., 'authentication logic', 'database models')",
                },
                "top_k": {
                    "type": "integer",
                    "description": "Number of results to return",
                    "default": 5,
                },
            },
            "required": ["query"],
        },
    },
}

READ_FILE_TOOL_DEFINITION = {
    "type": "function",
    "function": {
        "name": "read_file",
        "description": "Read the contents of a specific file",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Relative path to the file",
                },
                "start_line": {
                    "type": "integer",
                    "description": "Optional starting line number (1-indexed)",
                },
                "end_line": {
                    "type": "integer",
                    "description": "Optional ending line number (1-indexed)",
                },
            },
            "required": ["file_path"],
        },
    },
}

FIND_DEFINITION_TOOL_DEFINITION = {
    "type": "function",
    "function": {
        "name": "find_definition",
        "description": "Find where a function or class is defined",
        "parameters": {
            "type": "object",
            "properties": {
                "symbol_name": {
                    "type": "string",
                    "description": "Name of function or class to find",
                },
                "symbol_type": {
                    "type": "string",
                    "enum": ["function", "class", "any"],
                    "default": "any",
                },
            },
            "required": ["symbol_name"],
        },
    },
}