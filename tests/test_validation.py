"""
Unit tests for data validation utilities.

Tests the Schema, ValidationResult, and validation functions
for required fields, numeric ranges, and categorical values.
"""

import pytest
import pandas as pd
from src.common.validation import (
    Schema,
    ValidationResult,
    validate_required_fields,
    validate_numeric_ranges,
    validate_categorical_values
)


class TestSchema:
    """Tests for Schema class."""
    
    def test_schema_creation_empty(self):
        """Test creating an empty schema."""
        schema = Schema()
        assert schema.required_fields == set()
        assert schema.numeric_ranges == {}
        assert schema.categorical_values == {}
    
    def test_schema_creation_with_fields(self):
        """Test creating a schema with all field types."""
        schema = Schema(
            required_fields={'id', 'name', 'value'},
            numeric_ranges={'value': (0.0, 100.0), 'score': (0.0, 1.0)},
            categorical_values={'status': {'active', 'inactive'}}
        )
        assert schema.required_fields == {'id', 'name', 'value'}
        assert schema.numeric_ranges == {'value': (0.0, 100.0), 'score': (0.0, 1.0)}
        assert schema.categorical_values == {'status': {'active', 'inactive'}}


class TestValidationResult:
    """Tests for ValidationResult class."""
    
    def test_validation_result_valid(self):
        """Test creating a valid validation result."""
        result = ValidationResult(is_valid=True, valid_count=10, invalid_count=0)
        assert result.is_valid is True
        assert result.valid_count == 10
        assert result.invalid_count == 0
        assert result.errors == []
        assert result.error_details == {}
    
    def test_validation_result_invalid(self):
        """Test creating an invalid validation result."""
        result = ValidationResult(
            is_valid=False,
            errors=['Missing field: id'],
            valid_count=5,
            invalid_count=5,
            error_details={0: ['Missing field: id'], 1: ['Missing field: name']}
        )
        assert result.is_valid is False
        assert result.valid_count == 5
        assert result.invalid_count == 5
        assert len(result.errors) == 1
        assert len(result.error_details) == 2


class TestValidateRequiredFields:
    """Tests for validate_required_fields function."""
    
    def test_all_required_fields_present(self):
        """Test validation passes when all required fields are present and non-null."""
        data = pd.DataFrame({
            'id': [1, 2, 3],
            'name': ['A', 'B', 'C'],
            'value': [10.0, 20.0, 30.0]
        })
        required_fields = {'id', 'name', 'value'}
        
        result = validate_required_fields(data, required_fields)
        
        assert result.is_valid is True
        assert result.valid_count == 3
        assert result.invalid_count == 0
        assert result.errors == []
        assert result.error_details == {}
    
    def test_missing_required_column(self):
        """Test validation fails when a required column is missing."""
        data = pd.DataFrame({
            'id': [1, 2, 3],
            'name': ['A', 'B', 'C']
        })
        required_fields = {'id', 'name', 'value'}
        
        result = validate_required_fields(data, required_fields)
        
        assert result.is_valid is False
        assert result.valid_count == 0
        assert result.invalid_count == 3
        assert len(result.errors) == 1
        assert 'Missing required columns: value' in result.errors[0]
    
    def test_null_values_in_required_fields(self):
        """Test validation fails when required fields have null values."""
        data = pd.DataFrame({
            'id': [1, 2, None],
            'name': ['A', None, 'C'],
            'value': [10.0, 20.0, 30.0]
        })
        required_fields = {'id', 'name', 'value'}
        
        result = validate_required_fields(data, required_fields)
        
        assert result.is_valid is False
        assert result.valid_count == 1  # Only first row is valid
        assert result.invalid_count == 2
        assert len(result.errors) == 1
        assert '2 records with missing required fields' in result.errors[0]
        assert 1 in result.error_details
        assert 2 in result.error_details
    
    def test_empty_dataframe(self):
        """Test validation with empty DataFrame."""
        data = pd.DataFrame(columns=['id', 'name', 'value'])
        required_fields = {'id', 'name', 'value'}
        
        result = validate_required_fields(data, required_fields)
        
        assert result.is_valid is True
        assert result.valid_count == 0
        assert result.invalid_count == 0
    
    def test_no_required_fields(self):
        """Test validation with no required fields."""
        data = pd.DataFrame({
            'id': [1, 2, 3],
            'name': ['A', 'B', 'C']
        })
        required_fields = set()
        
        result = validate_required_fields(data, required_fields)
        
        assert result.is_valid is True
        assert result.valid_count == 3
        assert result.invalid_count == 0


class TestValidateNumericRanges:
    """Tests for validate_numeric_ranges function."""
    
    def test_all_values_in_range(self):
        """Test validation passes when all numeric values are in range."""
        data = pd.DataFrame({
            'score': [0.5, 0.8, 0.3],
            'value': [10.0, 50.0, 100.0]
        })
        numeric_ranges = {
            'score': (0.0, 1.0),
            'value': (0.0, 100.0)
        }
        
        result = validate_numeric_ranges(data, numeric_ranges)
        
        assert result.is_valid is True
        assert result.valid_count == 3
        assert result.invalid_count == 0
        assert result.errors == []
    
    def test_values_out_of_range(self):
        """Test validation fails when values are out of range."""
        data = pd.DataFrame({
            'score': [0.5, 1.5, -0.1],
            'value': [10.0, 50.0, 150.0]
        })
        numeric_ranges = {
            'score': (0.0, 1.0),
            'value': (0.0, 100.0)
        }
        
        result = validate_numeric_ranges(data, numeric_ranges)
        
        assert result.is_valid is False
        assert result.valid_count == 1  # Only first row is valid
        assert result.invalid_count == 2
        assert len(result.errors) == 1
        assert '2 records with out-of-range numeric values' in result.errors[0]
        assert 1 in result.error_details
        assert 2 in result.error_details
    
    def test_boundary_values(self):
        """Test validation with boundary values (inclusive)."""
        data = pd.DataFrame({
            'score': [0.0, 0.5, 1.0]
        })
        numeric_ranges = {'score': (0.0, 1.0)}
        
        result = validate_numeric_ranges(data, numeric_ranges)
        
        assert result.is_valid is True
        assert result.valid_count == 3
        assert result.invalid_count == 0
    
    def test_missing_numeric_column(self):
        """Test validation fails when a numeric column is missing."""
        data = pd.DataFrame({
            'score': [0.5, 0.8, 0.3]
        })
        numeric_ranges = {
            'score': (0.0, 1.0),
            'value': (0.0, 100.0)
        }
        
        result = validate_numeric_ranges(data, numeric_ranges)
        
        assert result.is_valid is False
        assert result.valid_count == 0
        assert result.invalid_count == 3
        assert 'Missing numeric columns: value' in result.errors[0]
    
    def test_null_values_ignored(self):
        """Test that null values are ignored in numeric range validation."""
        data = pd.DataFrame({
            'score': [0.5, None, 0.8]
        })
        numeric_ranges = {'score': (0.0, 1.0)}
        
        result = validate_numeric_ranges(data, numeric_ranges)
        
        # Null values are not considered invalid for range validation
        assert result.is_valid is True
        assert result.valid_count == 3
        assert result.invalid_count == 0
    
    def test_empty_numeric_ranges(self):
        """Test validation with no numeric ranges specified."""
        data = pd.DataFrame({
            'score': [0.5, 1.5, -0.1]
        })
        numeric_ranges = {}
        
        result = validate_numeric_ranges(data, numeric_ranges)
        
        assert result.is_valid is True
        assert result.valid_count == 3
        assert result.invalid_count == 0


class TestValidateCategoricalValues:
    """Tests for validate_categorical_values function."""
    
    def test_all_values_valid(self):
        """Test validation passes when all categorical values are valid."""
        data = pd.DataFrame({
            'status': ['active', 'inactive', 'active'],
            'type': ['A', 'B', 'A']
        })
        categorical_values = {
            'status': {'active', 'inactive'},
            'type': {'A', 'B', 'C'}
        }
        
        result = validate_categorical_values(data, categorical_values)
        
        assert result.is_valid is True
        assert result.valid_count == 3
        assert result.invalid_count == 0
        assert result.errors == []
    
    def test_invalid_categorical_values(self):
        """Test validation fails when categorical values are invalid."""
        data = pd.DataFrame({
            'status': ['active', 'pending', 'inactive'],
            'type': ['A', 'D', 'B']
        })
        categorical_values = {
            'status': {'active', 'inactive'},
            'type': {'A', 'B', 'C'}
        }
        
        result = validate_categorical_values(data, categorical_values)
        
        assert result.is_valid is False
        assert result.valid_count == 2  # First and third rows are valid
        assert result.invalid_count == 1
        assert len(result.errors) == 1
        assert '1 records with invalid categorical values' in result.errors[0]
        assert 1 in result.error_details
    
    def test_missing_categorical_column(self):
        """Test validation fails when a categorical column is missing."""
        data = pd.DataFrame({
            'status': ['active', 'inactive', 'active']
        })
        categorical_values = {
            'status': {'active', 'inactive'},
            'type': {'A', 'B', 'C'}
        }
        
        result = validate_categorical_values(data, categorical_values)
        
        assert result.is_valid is False
        assert result.valid_count == 0
        assert result.invalid_count == 3
        assert 'Missing categorical columns: type' in result.errors[0]
    
    def test_null_values_ignored(self):
        """Test that null values are ignored in categorical validation."""
        data = pd.DataFrame({
            'status': ['active', None, 'inactive']
        })
        categorical_values = {'status': {'active', 'inactive'}}
        
        result = validate_categorical_values(data, categorical_values)
        
        # Null values are not considered invalid for categorical validation
        assert result.is_valid is True
        assert result.valid_count == 3
        assert result.invalid_count == 0
    
    def test_empty_categorical_values(self):
        """Test validation with no categorical values specified."""
        data = pd.DataFrame({
            'status': ['active', 'pending', 'inactive']
        })
        categorical_values = {}
        
        result = validate_categorical_values(data, categorical_values)
        
        assert result.is_valid is True
        assert result.valid_count == 3
        assert result.invalid_count == 0
    
    def test_case_sensitive_validation(self):
        """Test that categorical validation is case-sensitive."""
        data = pd.DataFrame({
            'status': ['Active', 'INACTIVE', 'active']
        })
        categorical_values = {'status': {'active', 'inactive'}}
        
        result = validate_categorical_values(data, categorical_values)
        
        assert result.is_valid is False
        assert result.valid_count == 1  # Only 'active' is valid
        assert result.invalid_count == 2


class TestIntegratedValidation:
    """Tests for combined validation scenarios."""
    
    def test_multiple_validation_types(self):
        """Test combining multiple validation types."""
        data = pd.DataFrame({
            'id': [1, 2, 3],
            'name': ['A', 'B', 'C'],
            'score': [0.5, 0.8, 0.3],
            'status': ['active', 'inactive', 'active']
        })
        
        # Validate required fields
        result1 = validate_required_fields(data, {'id', 'name'})
        assert result1.is_valid is True
        
        # Validate numeric ranges
        result2 = validate_numeric_ranges(data, {'score': (0.0, 1.0)})
        assert result2.is_valid is True
        
        # Validate categorical values
        result3 = validate_categorical_values(data, {'status': {'active', 'inactive'}})
        assert result3.is_valid is True
    
    def test_mixed_valid_and_invalid_records(self):
        """Test with a mix of valid and invalid records."""
        data = pd.DataFrame({
            'id': [1, None, 3, 4],
            'score': [0.5, 0.8, 1.5, 0.3],
            'status': ['active', 'inactive', 'pending', 'active']
        })
        
        # Some records fail required field validation
        result1 = validate_required_fields(data, {'id'})
        assert result1.valid_count == 3
        assert result1.invalid_count == 1
        
        # Some records fail numeric range validation
        result2 = validate_numeric_ranges(data, {'score': (0.0, 1.0)})
        assert result2.valid_count == 3
        assert result2.invalid_count == 1
        
        # Some records fail categorical validation
        result3 = validate_categorical_values(data, {'status': {'active', 'inactive'}})
        assert result3.valid_count == 3
        assert result3.invalid_count == 1
