"""
Repository Loader for CodeMind.

Handles:
- Cloning GitHub repositories
- Parsing repository structure
- Extracting dependencies
- Building AST index
"""

import shutil
from pathlib import Path
from typing import Optional, List, Dict, Any
from git import Repo, GitCommandError
from loguru import logger

from codemind.schemas.dataset import RepositoryMetadata


class RepositoryLoader:
    """
    Load and parse repositories for analysis.
    
    Responsibilities:
    1. Clone from GitHub or load from local path
    2. Extract metadata (stars, language, dependencies)
    3. Parse code structure
    4. Build searchable index
    """
    
    def __init__(self, cache_dir: Path = Path("./repo_cache")):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    async def load_repository(
        self,
        repo_url_or_path: str,
        commit_sha: Optional[str] = None,
    ) -> tuple[Path, RepositoryMetadata]:
        """
        Load repository and extract metadata.
        
        Args:
            repo_url_or_path: GitHub URL or local path
            commit_sha: Specific commit to checkout (optional)
        
        Returns:
            (repo_path, metadata)
        """
        
        # Check if it's a local path
        local_path = Path(repo_url_or_path)
        if local_path.exists() and local_path.is_dir():
            logger.info(f"Loading local repository: {local_path}")
            repo_path = local_path
            metadata = self._extract_metadata(repo_path, repo_url_or_path)
            return repo_path, metadata
        
        # Otherwise, clone from GitHub
        logger.info(f"Cloning repository: {repo_url_or_path}")
        repo_path = await self._clone_repository(repo_url_or_path, commit_sha)
        metadata = self._extract_metadata(repo_path, repo_url_or_path)
        
        return repo_path, metadata
    
    async def _clone_repository(
        self,
        repo_url: str,
        commit_sha: Optional[str] = None,
    ) -> Path:
        """Clone repository to cache directory"""
        
        # Extract repo name from URL
        # https://github.com/owner/repo -> repo
        repo_name = repo_url.rstrip('/').split('/')[-1]
        if repo_name.endswith('.git'):
            repo_name = repo_name[:-4]
        
        target_dir = self.cache_dir / repo_name
        
        # If already exists, pull latest
        if target_dir.exists():
            logger.info(f"Repository already cached at {target_dir}")
            try:
                repo = Repo(target_dir)
                repo.remotes.origin.pull()
                logger.info("Pulled latest changes")
            except Exception as e:
                logger.warning(f"Failed to pull: {e}, using cached version")
        else:
            # Clone fresh
            try:
                repo = Repo.clone_from(repo_url, target_dir)
                logger.info(f"Cloned to {target_dir}")
            except GitCommandError as e:
                logger.error(f"Failed to clone {repo_url}: {e}")
                raise
        
        # Checkout specific commit if provided
        if commit_sha:
            repo = Repo(target_dir)
            repo.git.checkout(commit_sha)
            logger.info(f"Checked out commit {commit_sha}")
        
        return target_dir
    
    def _extract_metadata(
        self,
        repo_path: Path,
        repo_url: str,
    ) -> RepositoryMetadata:
        """Extract repository metadata"""
        
        logger.info("Extracting repository metadata...")
        
        # Count files and lines
        python_files = list(repo_path.rglob("*.py"))
        total_files = len(python_files)
        total_lines = 0
        
        for file_path in python_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    total_lines += len(f.readlines())
            except Exception:
                continue
        
        # Extract dependencies
        dependencies = self._extract_dependencies(repo_path)
        
        # Find test files
        test_files = [
            str(f.relative_to(repo_path))
            for f in python_files
            if 'test' in f.name.lower() or 'test' in str(f.parent).lower()
        ]
        
        # Find entry points
        entry_points = self._find_entry_points(repo_path, python_files)
        
        # Extract repo name and owner from URL or path
        repo_name = repo_path.name
        repo_owner = "unknown"
        
        if "github.com" in repo_url:
            parts = repo_url.rstrip('/').split('/')
            if len(parts) >= 2:
                repo_owner = parts[-2]
                repo_name = parts[-1].replace('.git', '')
        
        # Get commit SHA
        try:
            repo = Repo(repo_path)
            commit_sha = repo.head.commit.hexsha
            branch = repo.active_branch.name
        except Exception:
            commit_sha = "unknown"
            branch = "main"
        
        metadata = RepositoryMetadata(
            repo_url=repo_url,
            repo_name=repo_name,
            repo_owner=repo_owner,
            commit_sha=commit_sha,
            branch=branch,
            stars=0,  # TODO: fetch from GitHub API
            forks=0,  # TODO: fetch from GitHub API
            language="python",
            total_files=total_files,
            total_lines=total_lines,
            dependencies=dependencies,
            entry_points=entry_points,
            test_files=test_files[:10],  # Limit to 10
        )
        
        logger.info(f"Repository metadata: {total_files} files, {total_lines} lines")
        
        return metadata
    
    def _extract_dependencies(self, repo_path: Path) -> List[str]:
        """Extract Python dependencies from requirements.txt, setup.py, etc."""
        
        dependencies = []
        
        # Check requirements.txt
        req_file = repo_path / "requirements.txt"
        if req_file.exists():
            try:
                with open(req_file, 'r') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            # Extract package name (before ==, >=, etc.)
                            pkg = line.split('==')[0].split('>=')[0].split('<=')[0].strip()
                            dependencies.append(pkg)
            except Exception as e:
                logger.warning(f"Failed to parse requirements.txt: {e}")
        
        # Check pyproject.toml
        pyproject = repo_path / "pyproject.toml"
        if pyproject.exists():
            try:
                import tomli
                with open(pyproject, 'rb') as f:
                    data = tomli.load(f)
                    deps = data.get('project', {}).get('dependencies', [])
                    for dep in deps:
                        pkg = dep.split('==')[0].split('>=')[0].split('<=')[0].strip()
                        dependencies.append(pkg)
            except Exception as e:
                logger.warning(f"Failed to parse pyproject.toml: {e}")
        
        return list(set(dependencies))[:20]  # Limit to 20 unique
    
    def _find_entry_points(
        self,
        repo_path: Path,
        python_files: List[Path],
    ) -> List[str]:
        """Find main entry points (files with if __name__ == '__main__')"""
        
        entry_points = []
        
        for file_path in python_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if '__main__' in content:
                        rel_path = str(file_path.relative_to(repo_path))
                        entry_points.append(rel_path)
            except Exception:
                continue
        
        return entry_points[:10]  # Limit to 10
    
    def cleanup(self, repo_path: Path):
        """Remove cached repository"""
        if repo_path.exists() and repo_path.parent == self.cache_dir:
            shutil.rmtree(repo_path)
            logger.info(f"Cleaned up {repo_path}")