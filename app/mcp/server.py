from fastmcp import FastMCP

mcp = FastMCP("LoanWise Document Intelligence")


@mcp.tool()
def health_check() -> str:
    """Check whether the Document MCP server is operational."""
    return "Document MCP is healthy"
