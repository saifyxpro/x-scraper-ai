"""Export utilities for JSON and CSV formats."""
from __future__ import annotations

import csv
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, List, Union

import pandas as pd

logger = logging.getLogger(__name__)


def export_to_json(
    data: List[Any],
    filepath: Union[str, Path],
    indent: int = 2,
) -> Path:
    """
    Export data to JSON file.
    
    Args:
        data: List of objects with to_dict() method or dicts
        filepath: Output file path
        indent: JSON indentation
    
    Returns:
        Path to the created file
    """
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    # Convert objects to dicts
    records = []
    for item in data:
        if hasattr(item, "to_dict"):
            records.append(item.to_dict())
        elif isinstance(item, dict):
            records.append(item)
        else:
            records.append(str(item))
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=indent, ensure_ascii=False, default=str)
    
    logger.info("Exported %d items to %s", len(records), filepath)
    return filepath


def export_to_csv(
    data: List[Any],
    filepath: Union[str, Path],
) -> Path:
    """
    Export data to CSV file.
    
    Args:
        data: List of objects with to_dict() method or dicts
        filepath: Output file path
    
    Returns:
        Path to the created file
    """
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    if not data:
        # Create empty file
        filepath.touch()
        return filepath
    
    # Convert to dicts
    records = []
    for item in data:
        if hasattr(item, "to_dict"):
            records.append(item.to_dict())
        elif isinstance(item, dict):
            records.append(item)
        else:
            records.append({"value": str(item)})
    
    # Use pandas for robust CSV handling
    df = pd.DataFrame(records)
    
    # Flatten any list columns
    for col in df.columns:
        if df[col].apply(lambda x: isinstance(x, list)).any():
            df[col] = df[col].apply(lambda x: ", ".join(str(i) for i in x) if isinstance(x, list) else x)
    
    df.to_csv(filepath, index=False, encoding="utf-8", quoting=csv.QUOTE_NONNUMERIC)
    
    logger.info("Exported %d items to %s", len(records), filepath)
    return filepath


def generate_filename(prefix: str, extension: str) -> str:
    """Generate a unique filename with timestamp."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{timestamp}.{extension}"
