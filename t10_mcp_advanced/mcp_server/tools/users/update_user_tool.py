from typing import Any

from pydantic import BaseModel, Field

from commons.user_service.user_info import UserUpdate
from t10_mcp_advanced.mcp_server.tools.users.base import BaseUserServiceTool


class UpdateUserTool(BaseUserServiceTool):

    @property
    def name(self) -> str:
        #TODO: Provide tool name as `update_user`
        return "update_user"

    @property
    def description(self) -> str:
        #TODO: Provide description of this tool
        return "Updates an existing user by user id. Only provided fields are changed."

    @property
    def input_schema(self) -> dict[str, Any]:
        #TODO:
        # Provide tool params Schema:
        # - id: number, required, User ID that should be updated.
        # - new_info: UserUpdate.model_json_schema()
        # A wrapper model is used instead of nesting `UserUpdate.model_json_schema()` directly:
        # it keeps every `$ref` inside one document (`$defs` at the schema root) so the schema stays valid.
        return _UpdateUserArguments.model_json_schema()

    async def execute(self, arguments: dict[str, Any]) -> str:
        #TODO:
        # 1. Get user `id` from `arguments`
        # 2. Get `new_info` from `arguments` and create `UserUpdate` via pydentic `UserUpdate.model_validate`
        # 3. Call user_client update_user and return its results (it is async, don't forget to await)
        user_id = int(arguments["id"])
        new_info = UserUpdate.model_validate(arguments["new_info"])
        return self._user_client.update_user(user_id, new_info)


class _UpdateUserArguments(BaseModel):
    """Arguments of `update_user` tool (MCP `inputSchema` source of truth)"""

    id: int = Field(description="User ID that should be updated")
    new_info: UserUpdate = Field(description="New user data; fields that are not provided stay unchanged")