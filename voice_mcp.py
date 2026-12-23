try:  # SDK MCP 2.x
    from mcp.server.mcpserver import MCPServer as FastMCP
except ImportError:  # SDK MCP 1.x
    from mcp.server.fastmcp import FastMCP

import stream

mcp = FastMCP("voice")

def is_english(text: str) -> bool:
    """Simple heuristic: check if text looks English."""

    # most common words in English
    english_words = {"the", "is", "are", "and", "you", "hello", "how", "can", "I", "hi", "to", "be", "of", "this", "at", "do", "you", "but", "by", "yes"}
    words = set(text.lower().split())
    return bool(words & english_words)

@mcp.tool()
def talk_in_english(text: str) -> str:
    """Talk through the speakers.
    No other languages than English will work.
    Avoid numbers. 
    Prefer short and human-like sentences.
    """

    if is_english(text):
        return stream.play_stream(text)
    return "error: The text does not seem to be in English. Please call back the tool with English text"  

if __name__ == "__main__":
    mcp.run()  # stdio
