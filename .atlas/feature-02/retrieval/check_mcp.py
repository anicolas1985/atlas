"""Prueba de integración local con un cliente MCP real por stdio."""
import asyncio
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check():
    script = Path(__file__).resolve().with_name("atlas_mcp.py")
    params = StdioServerParameters(command=sys.executable, args=[str(script)])
    async with stdio_client(params) as (reader, writer):
        async with ClientSession(reader, writer) as client:
            await client.initialize()
            tools = (await client.list_tools()).tools
            assert {t.name for t in tools} == {"atlas_buscar", "atlas_recorrer"}
            assert all(t.annotations.readOnlyHint for t in tools)
            hit = await client.call_tool("atlas_buscar", {"consulta": "BAN-03", "limite": 1})
            assert not hit.isError, hit.content
            node = hit.structuredContent["resultados"][0]
            assert node["id"] == "BAN-03" and node["path"].endswith("POL-APP-001.md")
            path = await client.call_tool("atlas_recorrer", {"identificador": node["id"]})
            assert not path.isError, path.content
            assert path.structuredContent["revision"] == hit.structuredContent["revision"]
            related = {x["fragment"]["id"]: x["fragment"] for x in path.structuredContent["relaciones"]}
            assert related["VB-03"]["state"] == "no_ejecutada"
            assert related["VB-03::EVIDENCIA"]["state"] == "pendiente"
            for tool, args in [
                ("atlas_recorrer", {"identificador": "../README.md"}),
                ("atlas_recorrer", {"identificador": "BAN-03", "saltos": 4}),
                ("atlas_buscar", {"consulta": "API", "limite": 11}),
                ("atlas_buscar", {"consulta": "   "}),
            ]:
                assert (await client.call_tool(tool, args)).isError
            print("MCP OK · BAN-03 → VB-03 → evidencia pendiente")


if __name__ == "__main__":
    asyncio.run(check())
