from typing import Any

from pydantic import BaseModel, Field


class ToolSchema(BaseModel):
    """
    Represents a tool's JSON schema definition
    """

    name: "str" = Field(..., description="Tool name")
    input_schema: "dict[str, Any]" = Field(
        ..., description="JSON Schema for input validation"
    )
    output_schema: "dict[str, Any] | None" = Field(
        None, description="JSON Schema for output validation"
    )


class ValidationError(BaseModel):
    """
    Represents a single validation error
    """

    field_path: "str" = Field(..., description="JSON path to the failed field")
    message: "str" = Field(..., description="Human-readable error message")
    validator: str = Field(..., description="Validator that failed")
    expected: "Any" = Field(None, description="Expected value or type")
    actual: "Any" = Field(None, description="Actual value")


class ValidationResult(BaseModel):
    """
    Result of a validation operation
    """

    is_valid: "bool" = Field(..., description="Whether validation passed")
    errors: "list[ValidationError]" = Field(
        default_factory=list, description="List of validation errors"
    )
    validated_data: "dict[str, Any] | None" = Field(
        None, description="Validated data if validation passed"
    )

    @property
    def error_count(self) -> "int":
        return len(self.errors)

    def __bool__(self) -> "bool":
        return self.is_valid
