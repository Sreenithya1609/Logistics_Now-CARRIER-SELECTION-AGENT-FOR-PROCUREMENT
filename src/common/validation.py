"""
Data validation utilities for the Carrier Selection Agent.

This module provides utilities for validating data quality including:
- Schema definitions for expected data structures
- Validation result tracking
- Required field validation
- Numeric range validation
- Categorical value validation

Validates Requirements: 1.5, 17.1, 17.2, 17.3
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple
import pandas as pd


@dataclass
class Schema:
    """Defines expected data structure for validation.
    
    Attributes:
        required_fields: Set of field names that must be present and non-null
        numeric_ranges: Dictionary mapping numeric field names to (min, max) tuples
        categorical_values: Dictionary mapping categorical field names to sets of allowed values
    """
    required_fields: Set[str] = field(default_factory=set)
    numeric_ranges: Dict[str, Tuple[float, float]] = field(default_factory=dict)
    categorical_values: Dict[str, Set[str]] = field(default_factory=dict)


@dataclass
class ValidationResult:
    """Result of data validation.
    
    Attributes:
        is_valid: Whether the data passed all validation checks
        errors: List of validation error messages
        valid_count: Number of valid records
        invalid_count: Number of invalid records
        error_details: Dictionary mapping record indices to their specific errors
    """
    is_valid: bool
    errors: List[str] = field(default_factory=list)
    valid_count: int = 0
    invalid_count: int = 0
    error_details: Dict[int, List[str]] = field(default_factory=dict)


def validate_required_fields(data: pd.DataFrame, required_fields: Set[str]) -> ValidationResult:
    """
    Validate that required fields are present and non-null.
    
    Checks that all required fields exist in the DataFrame and that
    no values are missing (null/NaN) for those fields.
    
    Args:
        data: DataFrame to validate
        required_fields: Set of field names that must be present and non-null
        
    Returns:
        ValidationResult with validation status and error details
        
    Validates: Requirements 1.5, 17.1
    """
    errors = []
    error_details = {}
    
    # Check if required fields exist in the DataFrame
    missing_columns = required_fields - set(data.columns)
    if missing_columns:
        errors.append(f"Missing required columns: {', '.join(sorted(missing_columns))}")
        return ValidationResult(
            is_valid=False,
            errors=errors,
            valid_count=0,
            invalid_count=len(data)
        )
    
    # Check for null values in required fields
    valid_mask = pd.Series([True] * len(data), index=data.index)
    
    for field in required_fields:
        null_mask = data[field].isnull()
        if null_mask.any():
            null_indices = data[null_mask].index.tolist()
            for idx in null_indices:
                if idx not in error_details:
                    error_details[idx] = []
                error_details[idx].append(f"Missing required field: {field}")
            valid_mask &= ~null_mask
    
    valid_count = int(valid_mask.sum())
    invalid_count = len(data) - valid_count
    
    if invalid_count > 0:
        errors.append(f"Found {invalid_count} records with missing required fields")
    
    return ValidationResult(
        is_valid=bool(invalid_count == 0),
        errors=errors,
        valid_count=valid_count,
        invalid_count=invalid_count,
        error_details=error_details
    )


def validate_numeric_ranges(
    data: pd.DataFrame,
    numeric_ranges: Dict[str, Tuple[float, float]]
) -> ValidationResult:
    """
    Validate that numeric fields fall within expected ranges.
    
    Checks that numeric values are within specified [min, max] bounds.
    Handles both inclusive bounds.
    
    Args:
        data: DataFrame to validate
        numeric_ranges: Dictionary mapping field names to (min, max) tuples
        
    Returns:
        ValidationResult with validation status and error details
        
    Validates: Requirements 1.5, 17.2
    """
    errors = []
    error_details = {}
    
    # Check if numeric fields exist in the DataFrame
    missing_columns = set(numeric_ranges.keys()) - set(data.columns)
    if missing_columns:
        errors.append(f"Missing numeric columns: {', '.join(sorted(missing_columns))}")
        return ValidationResult(
            is_valid=False,
            errors=errors,
            valid_count=0,
            invalid_count=len(data)
        )
    
    valid_mask = pd.Series([True] * len(data), index=data.index)
    
    for field, (min_val, max_val) in numeric_ranges.items():
        # Skip null values (they should be caught by required field validation)
        non_null_mask = data[field].notnull()
        
        # Check if values are out of range
        out_of_range_mask = non_null_mask & (
            (data[field] < min_val) | (data[field] > max_val)
        )
        
        if out_of_range_mask.any():
            out_of_range_indices = data[out_of_range_mask].index.tolist()
            for idx in out_of_range_indices:
                if idx not in error_details:
                    error_details[idx] = []
                value = data.loc[idx, field]
                error_details[idx].append(
                    f"Field '{field}' value {value} out of range [{min_val}, {max_val}]"
                )
            valid_mask &= ~out_of_range_mask
    
    valid_count = int(valid_mask.sum())
    invalid_count = len(data) - valid_count
    
    if invalid_count > 0:
        errors.append(f"Found {invalid_count} records with out-of-range numeric values")
    
    return ValidationResult(
        is_valid=bool(invalid_count == 0),
        errors=errors,
        valid_count=valid_count,
        invalid_count=invalid_count,
        error_details=error_details
    )


def validate_categorical_values(
    data: pd.DataFrame,
    categorical_values: Dict[str, Set[str]]
) -> ValidationResult:
    """
    Validate that categorical fields contain only allowed values.
    
    Checks that categorical values are within the specified set of
    allowed values for each field.
    
    Args:
        data: DataFrame to validate
        categorical_values: Dictionary mapping field names to sets of allowed values
        
    Returns:
        ValidationResult with validation status and error details
        
    Validates: Requirements 1.5, 17.3
    """
    errors = []
    error_details = {}
    
    # Check if categorical fields exist in the DataFrame
    missing_columns = set(categorical_values.keys()) - set(data.columns)
    if missing_columns:
        errors.append(f"Missing categorical columns: {', '.join(sorted(missing_columns))}")
        return ValidationResult(
            is_valid=False,
            errors=errors,
            valid_count=0,
            invalid_count=len(data)
        )
    
    valid_mask = pd.Series([True] * len(data), index=data.index)
    
    for field, allowed_values in categorical_values.items():
        # Skip null values (they should be caught by required field validation)
        non_null_mask = data[field].notnull()
        
        # Convert to string for comparison
        field_values = data[field].astype(str)
        
        # Check if values are not in allowed set
        invalid_mask = non_null_mask & ~field_values.isin(allowed_values)
        
        if invalid_mask.any():
            invalid_indices = data[invalid_mask].index.tolist()
            for idx in invalid_indices:
                if idx not in error_details:
                    error_details[idx] = []
                value = data.loc[idx, field]
                error_details[idx].append(
                    f"Field '{field}' has invalid value '{value}'. "
                    f"Allowed values: {', '.join(sorted(allowed_values))}"
                )
            valid_mask &= ~invalid_mask
    
    valid_count = int(valid_mask.sum())
    invalid_count = len(data) - valid_count
    
    if invalid_count > 0:
        errors.append(f"Found {invalid_count} records with invalid categorical values")
    
    return ValidationResult(
        is_valid=bool(invalid_count == 0),
        errors=errors,
        valid_count=valid_count,
        invalid_count=invalid_count,
        error_details=error_details
    )
