from typing import Any


class McpValError(Exception):
    """
    Base exception for all mcpval errors
    """

    pass


class SchemaValidationError(McpValError):
    """
    Raised when the schema itself is invalid
    """

    pass


class ToolCallValidationError(McpValError):
    """
    Raised when tool call validation fails
    """

    def __init__(
        self,
        message: "str",
        errors: "list[dict[str, Any]] | None" = None,
        tool_name: "str | None" = None,
    ) -> "None":
        super().__init__(message)
        self.errors = errors or []
        self.tool_name = tool_name
