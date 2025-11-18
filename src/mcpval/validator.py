from typing import Any

from jsonschema import Draft202012Validator, SchemaError
from jsonschema import ValidationError as JsonSchemaValidationError

from mcpval.exceptions import SchemaValidationError
from mcpval.models import ToolSchema, ValidationError, ValidationResult


class ToolCallValidator:
    """
    Validates tool calls and responses against JSON schemas
    """

    def __init__(self, tool_schema: "ToolSchema", strict=False) -> "None":
        self.tool_schema = tool_schema
        self.strict = strict

        try:
            Draft202012Validator.check_schema(tool_schema.input_schema)
            if tool_schema.output_schema:
                Draft202012Validator.check_schema(tool_schema.output_schema)
        except SchemaError as e:
            raise SchemaValidationError(
                f"Invalid schema for tool '{tool_schema.name}': {e}"
            ) from e

        self._input_validator = Draft202012Validator(tool_schema.input_schema)
        self._output_validator = (
            Draft202012Validator(tool_schema.output_schema)
            if tool_schema.output_schema
            else None
        )

    def validate_input(self, data: "dict[str, Any]") -> "ValidationResult":
        return self._validate(data, self._input_validator)

    def validate_output(self, data: "dict[str, Any]") -> "ValidationResult":
        if not self._output_validator:
            raise ValueError(
                f"No output schema defined for tool '{self.tool_schema.name}'"
            )

        return self._validate(data, self._output_validator)

    def _validate(
        self,
        data: "dict[str, Any]",
        validator: "Draft202012Validator",  # type: ignore
    ) -> "ValidationResult":
        errors: list[ValidationError] = []

        for error in validator.iter_errors(data):
            errors.append(self._convert_error(error))

        if errors:
            return ValidationResult(is_valid=False, errors=errors, validated_data=None)

        return ValidationResult(is_valid=True, errors=[], validated_data=data)

    def _convert_error(self, error: "JsonSchemaValidationError") -> "ValidationError":
        """
        converts jsonschema ValidationError to ValidationError model
        """
        field_path = (
            ".".join(str(p) for p in error.absolute_path)
            if error.absolute_path
            else "<root>"
        )

        validator_name = error.validator
        message = error.message

        expected = error.validator_value if hasattr(error, "validator_value") else None
        actual = error.instance if error.instance is not None else None

        return ValidationError(
            field_path=field_path,
            message=message,
            validator=validator_name,
            expected=expected,
            actual=actual,
        )


def validate_tool_call(
    schema: "ToolSchema",
    input_data: "dict[str, Any]",
    strict=False,
) -> "ValidationResult":
    """
    function to validate a tool call input
    """
    validator = ToolCallValidator(schema, strict=strict)
    return validator.validate_input(input_data)


def validate_tool_response(
    schema: "ToolSchema",
    output_data: "dict[str, Any]",
    strict=False,
) -> "ValidationResult":
    """
    function to validate a tool response/output
    """
    validator = ToolCallValidator(schema, strict=strict)
    return validator.validate_output(output_data)
