import asyncio
import json

from commons.constants import OPENAI_API_KEY, OPENAI_TERRA_MODEL, DEFAULT_SYSTEM_PROMPT
from commons.models.message import Message
from commons.models.role import Role
from t11_mcp_auth.agent._agent import AgentMCPAuth
from t11_mcp_auth.agent.mcp_clients.api_key_mcp_client import ApiKeyMCPClient
from t11_mcp_auth.agent.mcp_clients.oauth_mcp_client import OauthHttpMCPClient

MCP_API_KEY: str = "dev-secret-key"


async def main():
    #TODO:
    # 1. Use either `ApiKeyMCPClient(mcp_server_url="http://localhost:8007/mcp", api_key=MCP_API_KEY)`
    #    or `OauthHttpMCPClient(mcp_server_url="http://localhost:8008/mcp")` as an async context manager
    #    (`async with ... as mcp_client:`) — all steps below happen inside this block
    # 2. Get available tools and print each one as indented JSON
    # 3. Create `AgentMCPAuth` with `api_key`, `model`, `tools`, and `mcp_client`
    # 4. Create a `messages` list with a single system `Message`
    # 5. Print a ready message and run an infinite loop:
    #    - Get user input; break if it equals "exit"
    #    - Append a user `Message` to `messages`
    #    - Call `await agent.get_completion(messages)` and append the returned `ai_message`
    # For the OAuth server (port 8008) swap the client below for:
    # `async with OauthHttpMCPClient(mcp_server_url="http://localhost:8008/mcp") as mcp_client:`
    async with ApiKeyMCPClient(
        mcp_server_url="http://localhost:8007/mcp",
        api_key=MCP_API_KEY
    ) as mcp_client:
        tools = await mcp_client.get_tools()
        print(json.dumps(tools, indent=2))

        agent = AgentMCPAuth(
            api_key=OPENAI_API_KEY,
            model=OPENAI_TERRA_MODEL,
            tools=tools,
            mcp_client=mcp_client
        )

        messages = [Message(role=Role.SYSTEM, content=DEFAULT_SYSTEM_PROMPT)]
        print("🤖 Agent is ready. Type your request (or 'exit' to quit).")
        await _run_console_chat(agent, messages)


async def _run_console_chat(agent: AgentMCPAuth, messages: list[Message]) -> None:
    """Read user input until `exit` and keep the whole conversation in `messages`"""
    while True:
        user_input = input("\n> ").strip()
        if user_input.lower() == "exit":
            break

        messages.append(Message(role=Role.USER, content=user_input))
        ai_message = await agent.get_completion(messages)
        messages.append(ai_message)


if __name__ == "__main__":
    asyncio.run(main())