"""
Dataset Builder for CodeMind.

Handles:
- Dataset compilation
- Schema validation
- Export to multiple formats (JSONL, Parquet, HuggingFace)
- Dataset versioning
"""

import json
from pathlib import Path
from datetime import datetime
from typing import List, Optional
from loguru import logger

from codemind.schemas.dataset import DatasetSample


class DatasetBuilder:
    """
    Build and export datasets in various formats.
    
    Supported formats:
    - JSONL (for streaming, line-by-line processing)
    - Parquet (for analytics, efficient storage)
    - HuggingFace Datasets (for ML training, sharing)
    """
    
    def __init__(self, output_dir: Path):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def build_dataset(
        self,
        samples: List[DatasetSample],
        experiment_id: str,
        version: str = "0.1.0",
    ) -> Path:
        """
        Build dataset from samples.
        
        Args:
            samples: List of dataset samples
            experiment_id: Experiment identifier
            version: Dataset version
        
        Returns:
            Path to dataset directory
        """
        
        if not samples:
            logger.warning("No samples to build dataset")
            return self.output_dir
        
        logger.info(f"Building dataset with {len(samples)} samples")
        
        # Create experiment directory
        exp_dir = self.output_dir / experiment_id
        exp_dir.mkdir(parents=True, exist_ok=True)
        
        # Validate samples
        valid_samples = self._validate_samples(samples)
        logger.info(f"Validated {len(valid_samples)}/{len(samples)} samples")
        
        # Save metadata
        self._save_metadata(exp_dir, valid_samples, experiment_id, version)
        
        logger.success(f"Dataset built at {exp_dir}")
        return exp_dir
    
    def export_jsonl(
        self,
        samples: List[DatasetSample],
        output_path: Path,
    ):
        """Export dataset to JSONL format"""
        
        logger.info(f"Exporting {len(samples)} samples to JSONL: {output_path}")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for sample in samples:
                # Convert to dict and handle datetime serialization
                sample_dict = sample.model_dump()
                json_line = json.dumps(sample_dict, default=str)
                f.write(json_line + '\n')
        
        logger.success(f"Exported to {output_path}")
    
    def export_parquet(
        self,
        samples: List[DatasetSample],
        output_path: Path,
    ):
        """Export dataset to Parquet format"""
        
        try:
            import pyarrow as pa
            import pyarrow.parquet as pq
        except ImportError:
            logger.error("pyarrow not installed, skipping Parquet export")
            return
        
        logger.info(f"Exporting {len(samples)} samples to Parquet: {output_path}")
        
        # Convert samples to dictionaries
        records = [sample.model_dump() for sample in samples]
        
        # Create PyArrow table
        table = pa.Table.from_pylist(records)
        
        # Write to Parquet
        pq.write_table(table, output_path, compression='snappy')
        
        logger.success(f"Exported to {output_path}")
    
    def export_huggingface(
        self,
        samples: List[DatasetSample],
        dataset_name: str,
        output_path: Path,
    ):
        """Export dataset to HuggingFace format"""
        
        try:
            from datasets import Dataset, Features, Value, Sequence
        except ImportError:
            logger.error("datasets not installed, skipping HuggingFace export")
            return
        
        logger.info(f"Exporting {len(samples)} samples to HuggingFace format")
        
        # Convert to dict format
        records = [sample.model_dump() for sample in samples]
        
        # Create HuggingFace dataset
        dataset = Dataset.from_list(records)
        
        # Save to disk
        dataset.save_to_disk(str(output_path))
        
        logger.success(f"HuggingFace dataset saved to {output_path}")
        
        # Generate dataset card
        self._generate_dataset_card(output_path, dataset_name, len(samples))
    
    def _validate_samples(
        self,
        samples: List[DatasetSample],
    ) -> List[DatasetSample]:
        """Validate dataset samples"""
        
        valid_samples = []
        
        for i, sample in enumerate(samples):
            try:
                # Pydantic validation happens automatically
                # Additional custom validation can go here
                
                # Check for required fields
                if not sample.conversation_id:
                    logger.warning(f"Sample {i} missing conversation_id")
                    continue
                
                if not sample.turns:
                    logger.warning(f"Sample {i} has no conversation turns")
                    continue
                
                valid_samples.append(sample)
                
            except Exception as e:
                logger.error(f"Sample {i} validation failed: {e}")
                continue
        
        return valid_samples
    
    def _save_metadata(
        self,
        exp_dir: Path,
        samples: List[DatasetSample],
        experiment_id: str,
        version: str,
    ):
        """Save dataset metadata"""
        
        metadata = {
            "experiment_id": experiment_id,
            "version": version,
            "created_at": datetime.utcnow().isoformat(),
            "num_samples": len(samples),
            "total_tokens": sum(s.total_tokens for s in samples),
            "total_cost_usd": sum(s.total_cost_usd for s in samples),
            "models_used": list(set(s.model_name for s in samples)),
            "task_types": list(set(s.task_type.value for s in samples)),
            "repositories": list(set(s.repository.repo_name for s in samples)),
        }
        
        metadata_path = exp_dir / "metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Saved metadata to {metadata_path}")
    
    def _generate_dataset_card(
        self,
        output_path: Path,
        dataset_name: str,
        num_samples: int,
    ):
        """Generate HuggingFace dataset card (README.md)"""
        
        card_content = f"""---
dataset_info:
  dataset_name: {dataset_name}
  features:
    - name: conversation_id
      dtype: string
    - name: task_type
      dtype: string
    - name: model_name
      dtype: string
  num_samples: {num_samples}
  splits:
    - name: train
      num_samples: {num_samples}
---

# {dataset_name}

## Dataset Description

This dataset contains behavioral traces of LLM agents solving software engineering tasks.

### Dataset Summary

- **Number of Samples**: {num_samples}
- **Task Types**: Bug fixing, refactoring, debugging, test generation
- **Models**: GPT-4, Claude 3, and others

### Dataset Structure

Each sample contains:
- Full conversation history
- Reasoning traces
- Tool usage patterns
- Behavioral metrics (hallucinations, reasoning depth, context drift)
- Ground truth comparisons

## Usage

```python
from datasets import load_dataset

dataset = load_dataset("{dataset_name}")

# Access samples
for sample in dataset["train"]:
    print(sample["conversation_id"])
    print(sample["behavioral_metrics"])
```

## Citation

If you use this dataset, please cite:

```bibtex
@misc{{codemind2024,
  title={{CodeMind: Behavioral Intelligence Framework}},
  author={{Your Name}},
  year={{2024}}
}}
```

## License

MIT License
"""
        
        readme_path = output_path / "README.md"
        with open(readme_path, 'w') as f:
            f.write(card_content)
        
        logger.info(f"Generated dataset card at {readme_path}")


class DatasetVersioner:
    """
    Version control for datasets.
    
    Tracks:
    - Dataset versions
    - Schema changes
    - Sample additions/updates
    """
    
    def __init__(self, base_dir: Path):
        self.base_dir = Path(base_dir)
        self.versions_file = self.base_dir / "versions.json"
    
    def register_version(
        self,
        version: str,
        experiment_id: str,
        num_samples: int,
        description: str,
    ):
        """Register a new dataset version"""
        
        versions = self._load_versions()
        
        versions[version] = {
            "experiment_id": experiment_id,
            "num_samples": num_samples,
            "description": description,
            "created_at": datetime.utcnow().isoformat(),
        }
        
        self._save_versions(versions)
        logger.info(f"Registered dataset version {version}")
    
    def _load_versions(self) -> dict:
        """Load version history"""
        if self.versions_file.exists():
            with open(self.versions_file, 'r') as f:
                return json.load(f)
        return {}
    
    def _save_versions(self, versions: dict):
        """Save version history"""
        self.base_dir.mkdir(parents=True, exist_ok=True)
        with open(self.versions_file, 'w') as f:
            json.dump(versions, f, indent=2)