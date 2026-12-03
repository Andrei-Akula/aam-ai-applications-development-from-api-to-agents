import json
import uuid
from typing import Optional, Any
import aiohttp


MCP_SESSION_ID_HEADER = "Mcp-Session-Id"
MCP_ACCEPT_HEADER = "application/json, text/event-stream"

class CustomMCPClient:
    """Pure Python MCP client without external MCP libraries"""

    def __init__(self, mcp_server_url: str) -> None:
        self.server_url = mcp_server_url
        self.session_id: Optional[str] = None
        self.http_session: Optional[aiohttp.ClientSession] = None

    @classmethod
    async def create(cls, mcp_server_url: str) -> 'CustomMCPClient':
        """Async factory method to create and connect CustomMCPClient"""
        instance = cls(mcp_server_url)
        await instance.connect()
        return instance

    def _build_headers(self, include_session_id: bool = True) -> dict[str, str]:
        """Build JSON-RPC HTTP headers (MCP server requires both JSON and SSE in `Accept`)"""
        headers = {
            "Content-Type": "application/json",
            "Accept": MCP_ACCEPT_HEADER
        }
        if include_session_id and self.session_id:
            headers[MCP_SESSION_ID_HEADER] = self.session_id

        return headers

    async def _send_request(
            self,
            method: str,
            params: Optional[dict[str, Any]] = None,
            allow_reinit: bool = True
    ) -> dict[str, Any]:
        """Send JSON-RPC request to MCP server"""
        #TODO:
        # 1. Check session is present
        # 2. Prepare request body and don't forget to add parameters there if they are present. Sample of request body see in Postman collection
        # 3. Prepare headers dict. Remember that according to protocol MCP Server Accept application/json and text/event-stream
        # 4. Add session ID header for non-initialize requests (notify, discovery, operation):
        # 5. Make POST request using `self.http_session.post()` as `response` with:
        #       - url: self.server_url
        #       - json: request_data
        #       - headers: headers
        #    And:
        #       - If `not self.session_id` and `response.headers.get(MCP_SESSION_ID_HEADER)` exists, set `self.session_id = response.headers[MCP_SESSION_ID_HEADER]`
        #       - If `response.status == 202`, return empty dict `{}` (successful notification)
        #       - Get `content-type` from response headers
        #       - If `'text/event-stream' in content_type.lower()`:
        #           - call `await self._parse_sse_response_streaming(response)` and assign to `response_data`
        #         Otherwise call `await response.json()` and assign to `response_data`
        #       - If "error" in `response_data`, extract `error = response_data["error"]` and raise RuntimeError(f"MCP Error {error['code']}: {error['message']}")
        #       - Return `response_data`
        if self.http_session is None:
            raise RuntimeError("HTTP session not initialized")

        request_data = {
            "jsonrpc": "2.0",
            "id": str(uuid.uuid4()),
            "method": method
        }
        if params is not None:
            request_data["params"] = params

        headers = self._build_headers(include_session_id=method != "initialize")

        async with self.http_session.post(self.server_url, json=request_data, headers=headers) as response:
            if not self.session_id:
                session_id = response.headers.get(MCP_SESSION_ID_HEADER)
                if session_id:
                    self.session_id = session_id

            if response.status == 404 and method != "initialize":
                # Spec (Transports → Session Management): on HTTP 404 the client MUST start
                # a new session. The retry below lives outside this response context.
                if not allow_reinit:
                    raise RuntimeError("MCP session terminated by the server (HTTP 404)")
            elif response.status == 202:
                return {}

            else:
                response_data = await self._read_response_payload(response)

                if "error" in response_data:
                    error = response_data["error"]
                    raise RuntimeError(f"MCP Error {error['code']}: {error['message']}")

                return response_data

        print("    MCP session expired (HTTP 404); starting a new session")
        await self._start_session()
        return await self._send_request(method, params, allow_reinit=False)

    async def _start_session(self) -> dict[str, Any]:
        """Negotiate a fresh session: `initialize` without a session id, then `notifications/initialized`"""
        self.session_id = None
        init_params = {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "clientInfo": {"name": "my-custom-mcp-client", "version": "1.0.0"}
        }
        init_result = await self._send_request("initialize", init_params)
        await self._send_notification("notifications/initialized")

        return init_result

    async def _read_response_payload(self, response: aiohttp.ClientResponse) -> dict[str, Any]:
        """Read JSON-RPC payload from either an SSE stream or a plain JSON body"""
        content_type = response.headers.get("content-type", "").lower()
        if "text/event-stream" in content_type:
            return await self._parse_sse_response_streaming(response)
        if "application/json" in content_type:
            return await response.json()

        raise RuntimeError(f"MCP HTTP {response.status}: {await response.text()}")

    async def _parse_sse_response_streaming(self, response: aiohttp.ClientResponse) -> dict[str, Any]:
        """Parse Server-Sent Events response with streaming"""
        #TODO:
        # Response stream sample:
        # data: {
        #     "jsonrpc": "2.0",
        #     "id": 1,
        #     "result": {
        #         "content": [
        #             {
        #                 "type": "text",
        #                 "text": "some tool call result"
        #             }
        #         ]
        #     }
        # }
        # data: [DONE]
        # ---
        # 1. Make async loop from the `response.content`
        #       - create `line_str` from `line.decode('utf-8').strip()`
        #       - if line is not present or starts with ':' skip iteration (with continue)
        #       - if line starts with 'data: ' then:
        #           - extract data part: `data_part = line[6:]` (remove 'data: ' prefix)
        #           - If `data_part != '[DONE]'`, then `return json.loads(data_part)` (we just need first chunk since MCP tool returns response with 1 chunk)
        # 2. raise RuntimeError("No valid data found in SSE response")
        async for raw_line in response.content:
            line_str = raw_line.decode('utf-8').strip()

            if not line_str or line_str.startswith(':'):
                continue

            if line_str.startswith('data: '):
                data_part = line_str[6:]
                if data_part != '[DONE]':
                    return json.loads(data_part)

        raise RuntimeError("No valid data found in SSE response")

    async def connect(self) -> None:
        """Connect to MCP server and initialize session"""
        #TODO:
        # 1. Set up aiohttp.ClientTimeout with `total=30, connect=10`
        # 2. Set up aiohttp.TCPConnector with `limit=100, limit_per_host=10`
        # 2. Set up  HTTP session: aiohttp.ClientSession with `timeout=timeout, connector=connector`
        # 3. Try-except block:
        #       - Create `init_params` dictionary with:
        #           - "protocolVersion": "2024-11-05"
        #           - "capabilities": {"tools": {}}
        #           - "clientInfo": {"name": "my-custom-mcp-client", "version": "1.0.0"}
        #       - Call `await self._send_request("initialize", init_params)` and save result into variable (to print later capabilities of MCP Server)
        #       - Call `await self._send_notification("notifications/initialized")`
        #       - Print capabilities (from init request)
        # 4. Catch Exception as `e` and raise RuntimeError(f"Failed to connect to MCP server: {e}")
        timeout = aiohttp.ClientTimeout(total=30, connect=10)
        connector = aiohttp.TCPConnector(limit=100, limit_per_host=10)
        self.http_session = aiohttp.ClientSession(timeout=timeout, connector=connector)

        try:
            init_result = await self._start_session()
        except Exception as e:
            await self.http_session.close()
            self.http_session = None
            raise RuntimeError(f"Failed to connect to MCP server: {e}")

        capabilities = init_result.get("result", {}).get("capabilities", {})
        print(f"    Server capabilities: {json.dumps(capabilities)}")

    async def _send_notification(self, method: str) -> None:
        """Send notification (no response expected)"""
        #TODO:
        # 1. Check if `self.http_session` is None, raise RuntimeError("HTTP session not initialized")
        # 2. Create `request_data` dictionary with:
        #       - "jsonrpc": "2.0"
        #       - "method": method
        # 3. Create `headers` dictionary with:
        #       - "Content-Type": "application/json"
        #       - "Accept": "application/json, text/event-stream" (Pay attention that it required both!)
        # 4. If `self.session_id` exists, add `headers[MCP_SESSION_ID_HEADER] = self.session_id`
        # 5. Make async POST request using `self.http_session.post()` as `response` with:
        #       - url: self.server_url
        #       - json: request_data
        #       - headers: headers
        #    If MCP_SESSION_ID_HEADER exists in `response.headers`, set `self.session_id = response.headers[MCP_SESSION_ID_HEADER]` and print session ID
        if self.http_session is None:
            raise RuntimeError("HTTP session not initialized")

        request_data = {
            "jsonrpc": "2.0",
            "method": method
        }

        async with self.http_session.post(self.server_url, json=request_data, headers=self._build_headers()) as response:
            session_id = response.headers.get(MCP_SESSION_ID_HEADER)
            if session_id:
                self.session_id = session_id
                print(f"    Session ID: {self.session_id}")

            if response.status >= 400:
                raise RuntimeError(f"MCP HTTP {response.status}: {await response.text()}")

    async def get_tools(self) -> list[dict[str, Any]]:
        """Get available tools from MCP server"""
        #TODO:
        # 1. Check if session is present
        # 2. Send request with method `tools/list`
        # 3. Extract tools from response. See response sample in postman
        # 4. Return list with dicts with tool schemas. It should be provided according to OpenAI specification
        # https://platform.openai.com/docs/guides/function-calling#defining-functions
        if self.session_id is None:
            raise RuntimeError("MCP session not initialized. Call connect() first.")

        response = await self._send_request("tools/list")
        mcp_tools = response.get("result", {}).get("tools", [])

        return [
            {
                "type": "function",
                "function": {
                    "name": tool["name"],
                    "description": tool.get("description", ""),
                    "parameters": tool["inputSchema"]
                }
            }
            for tool in mcp_tools
        ]

    async def call_tool(self, tool_name: str, tool_args: dict[str, Any]) -> Any:
        """Call a specific tool on the MCP server"""
        #TODO:
        # 1. Check if `self.http_session` is None, raise RuntimeError("MCP client not connected. Call connect() first.") if so
        # 2. print(f"    Calling `{tool_name}` with {tool_args}")
        # 3. Create `params` dictionary with:
        #       - "name": tool_name
        #       - "arguments": tool_args
        # 4. Call `await self._send_request("tools/call", params)` and assign to `response`
        #       response sample:
        #       {
        #           "jsonrpc": "2.0",
        #           "id": 1,
        #           "result": {
        #               "content": [
        #                   {
        #                       "type": "text",
        #                       "text": "some tool call result"
        #                   }
        #                ]
        #           }
        #       }
        # 5. Extract content using walrus operator: `if content:= response["result"].get("content", [])`
        # 6. Extract first item using walrus operator: `if item := content[0]`
        # 7. Extract text result: `text_result = item.get("text", "")`
        # 8. print(f"    ⚙️: {text_result}\n")
        # 9. Return `text_result`
        # 10. If no content found, return "Unexpected error occurred!"
        if self.http_session is None:
            raise RuntimeError("MCP client not connected. Call connect() first.")

        print(f"    Calling `{tool_name}` with {tool_args}")

        params = {
            "name": tool_name,
            "arguments": tool_args
        }
        response = await self._send_request("tools/call", params)

        if content := response.get("result", {}).get("content", []):
            if item := content[0]:
                text_result = item.get("text", "")
                print(f"    ⚙️: {text_result}\n")
                return text_result

        return "Unexpected error occurred!"

    async def close(self) -> None:
        """Close the underlying HTTP session and forget the MCP session id"""
        if self.http_session is not None:
            await self.http_session.close()
            self.http_session = None