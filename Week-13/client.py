
import asyncio
import sys

from mcp import Client, StdioServerParameters
from mcp.types import TextResourceContents


async def main():

    # Configure MCP server process
    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "server.main"]
    )

    # Connect to MCP server
    async with Client(server) as client:

        print("\n=== MCP SERVER CONNECTED ===")
        print("\nServer:", client.server_info.name)

        # 1. Discover tools
        tools = await client.list_tools()

        print("\n=== AVAILABLE TOOLS ===")
        for tool in tools.tools:
            print(tool.name)

        # 2. Discover resources
        resources = await client.list_resources()

        print("\n=== AVAILABLE RESOURCES ===")
        for resource in resources.resources:
            print(resource.uri)

        # 3. Discover resource templates
        templates = await client.list_resource_templates()

        print("\n=== RESOURCE TEMPLATES ===")
        for template in templates.resource_templates:
            print(template.uri_template)

        # 4. Read training catalog
        print("\n=== TRAINING CATALOG ===")

        catalog = await client.read_resource("training://catalog")

        for content in catalog.contents:
            if isinstance(content, TextResourceContents):
                print(content.text)

        # 5. Read training details
        print("\n=== TRAINING DETAILS ===")

        details = await client.read_resource(
            "training://details/101"
        )

        for content in details.contents:
            if isinstance(content, TextResourceContents):
                print(content.text)

        # 6. List trainings
        print("\n=== LIST TRAININGS TOOL ===")

        result = await client.call_tool("list_trainings", {})
        for item in result.content:
            if hasattr(item, "text"):
                print(item.text)

        # 7. Get training
        print("\n=== GET TRAINING TOOL ===")

        result = await client.call_tool(
            "get_training",
            {"training_id": 102}
        )

        for item in result.content:
            if hasattr(item, "text"):
                print(item.text)

        # 8. Search trainings
        print("\n=== SEARCH TRAININGS TOOL ===")

        result = await client.call_tool(
            "search_trainings",
            {"keyword": "AI"}
        )

        for item in result.content:
            if hasattr(item, "text"):
                print(item.text)

        # 9. Invalid training ID
        print("\n=== INVALID TRAINING ID ===")

        result = await client.call_tool(
            "get_training",
            {"training_id": 999}
        )

        print(result)

        # 10. Invalid search keyword
        print("\n=== INVALID SEARCH KEYWORD ===")

        result = await client.call_tool(
            "search_trainings",
            {"keyword": "A"}
        )

        print(result)

        # 11. Invalid resource
        print("\n=== INVALID RESOURCE ===")

        try:
            await client.read_resource(
                "training://details/999"
            )
        except Exception as e:
            print("Expected error:", e)


if __name__ == "__main__":
    asyncio.run(main())
