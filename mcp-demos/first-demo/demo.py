from mcp.server import MCPServer

mcp = MCPServer("Demo Server")

@mcp.tool()
def add(a: int, b: int) -> int:
    return a+b

if __name__=="main":
    # mcp.run(transport="streamable-http", host="0.0.0.0", port=8000)
    mcp.run()