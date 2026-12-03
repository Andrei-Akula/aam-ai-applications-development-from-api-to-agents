import asyncio
import socket
from typing import Any
from urllib.parse import urlparse

from commons.constants import OPENAI_API_KEY, OPENAI_TERRA_MODEL
from commons.models.message import Message
from commons.models.role import Role
from t10_mcp_advanced.agent.agent import CustomAgentMCP
from t10_mcp_advanced.agent.clients.custom_mcp_client import CustomMCPClient
from t10_mcp_advanced.agent.clients.mcp_client import MCPClient

UMS_MCP_SERVER_URL = "http://localhost:8006/mcp"
FETCH_MCP_SERVER_URL = "https://remote.mcpservers.org/fetch/mcp"

SYSTEM_PROMPT = """
You are a helpful assistant that answers user requests by calling the tools provided to you.
Always prefer a tool call over guessing: when the user asks about users in the system, use the user management tools.
When the user asks to read a web page, use the fetch tools.
Answer concisely and describe what you have done.
"""

MCPClientType = MCPClient | CustomMCPClient


async def main():
    #TODO:
    # 1. Take a look what applies CustomAgentMCP
    # 2. Create empty list where you save tools from MCP Servers later
    # 3. Create empty dict where where key is str (tool name) and value is instance of MCPClient or CustomMCPClient
    # 4. Create UMS MCPClient, url is `http://localhost:8006/mcp` (use static method create and don't forget that its async)
    # 5. Collect tools and dict [tool name, mcp client]
    # 6. Do steps 4 and 5 for `https://remote.mcpservers.org/fetch/mcp`
    # 7. Create CustomAgentMCP
    # 8. Create array with Messages and add there System message with simple instructions for LLM that it should help to handle user request
    # 9. Create simple console chat (as we done in previous tasks)
    tools: list[dict[str, Any]] = []
    tool_name_client_map: dict[str, MCPClientType] = {}
    connected_clients: list[MCPClientType] = []

    # Step 4 of the task: SDK-based client. Replace with
    # `await CustomMCPClient.create(UMS_MCP_SERVER_URL)` to exercise the raw JSON-RPC client.
    _ensure_server_is_up(UMS_MCP_SERVER_URL)
    ums_client = await MCPClient.create(UMS_MCP_SERVER_URL)
    connected_clients.append(ums_client)
    await _add_server_tools(ums_client, tools, tool_name_client_map)

    # Step 6 of the task: a public MCP server. It is optional at runtime —
    # the console chat below still works with UMS tools when the host is unreachable.
    if _is_port_open(FETCH_MCP_SERVER_URL):
        fetch_client = await MCPClient.create(FETCH_MCP_SERVER_URL)
        connected_clients.append(fetch_client)
        await _add_server_tools(fetch_client, tools, tool_name_client_map)
    else:
        print(f"    {FETCH_MCP_SERVER_URL} is unreachable; continuing with UMS tools only")

    agent = CustomAgentMCP(
        api_key=OPENAI_API_KEY,
        model=OPENAI_TERRA_MODEL,
        tools=tools,
        tool_name_client_map=tool_name_client_map
    )

    messages = [Message(role=Role.SYSTEM, content=SYSTEM_PROMPT)]
    try:
        await _run_console_chat(agent, messages)
    finally:
        for client in connected_clients:
            await client.close()


def _is_port_open(url: str, timeout: float = 1.0) -> bool:
    """Pre-flight check: can we open a TCP connection to the host/port of `url`?"""
    parsed = urlparse(url)
    if not parsed.hostname:
        return False

    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    try:
        with socket.create_connection((parsed.hostname, port), timeout=timeout):
            return True
    except OSError:
        return False


def _ensure_server_is_up(url: str) -> None:
    """Raise a readable error instead of a raw transport failure when a required server is down"""
    if not _is_port_open(url):
        raise RuntimeError(
            f"MCP server is not reachable at {url}. "
            "Start it first: cd t10_mcp_advanced/mcp_server && python server.py"
        )


async def _add_server_tools(
        client: MCPClientType,
        tools: list[dict[str, Any]],
        tool_name_client_map: dict[str, MCPClientType]
) -> None:
    """Register tools of one MCP server: shared schema list plus tool name -> owning client map"""
    server_tools = await client.get_tools()
    for tool in server_tools:
        tools.append(tool)
        tool_name_client_map[tool["function"]["name"]] = client

    print(f"    {client.server_url}: {len(server_tools)} tools")


async def _run_console_chat(agent: CustomAgentMCP, messages: list[Message]) -> None:
    """Read user input from the console until `exit` and keep the whole conversation in `messages`"""
    while True:
        user_input = input("\n> ").strip()
        if user_input.lower() == "exit":
            break

        messages.append(Message(role=Role.USER, content=user_input))
        ai_message = await agent.get_completion(messages)
        messages.append(ai_message)
        print()


if __name__ == "__main__":
    asyncio.run(main())


# Check if Arkadiy Dobkin present as a user, if not then search info about him in the web and add him