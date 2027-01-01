"""The MCP server in worker/ documents every tool argument, marks every tool read-only, and shows the same icon as
server.json. Directories such as mcptry score servers on exactly this, and agents pick tools from these descriptions."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]

SCRIPT = """
import worker from "%s";
const post = (body) => worker.fetch(new Request("https://pqcouncil.com/mcp", {method: "POST",
  headers: {"content-type": "application/json"}, body: JSON.stringify(body)}), {}, {waitUntil() {}});
const list = await (await post({jsonrpc: "2.0", id: 1, method: "tools/list"})).json();
const init = await (await post({jsonrpc: "2.0", id: 2, method: "initialize", params: {}})).json();
console.log(JSON.stringify({tools: list.result.tools, server: init.result.serverInfo}));
"""


@pytest.fixture(scope="module")
def mcp():
    if not shutil.which("node"):
        pytest.skip("node is not installed")
    src = (ROOT / "worker" / "src" / "index.js").as_uri()
    out = subprocess.run(["node", "--input-type=module", "-e", SCRIPT % src], capture_output=True, text=True,
                         timeout=60, check=True)
    return json.loads(out.stdout.strip().splitlines()[-1])


def test_every_argument_is_described(mcp):
    assert {t["name"] for t in mcp["tools"]} == {"pq_summary", "get_asset", "list_assets", "find_institution",
                                                  "compare", "list_bridges"}
    for tool in mcp["tools"]:
        assert tool["description"] and tool["title"], tool["name"]
        schema = tool["inputSchema"]
        assert schema["type"] == "object" and schema.get("additionalProperties") is False, tool["name"]
        for arg, spec in schema["properties"].items():
            assert len(spec.get("description", "")) >= 20, f"{tool['name']}.{arg} has no description"
        assert set(schema.get("required", [])) <= set(schema["properties"]), tool["name"]


def test_every_tool_is_marked_read_only(mcp):
    for tool in mcp["tools"]:
        a = tool["annotations"]
        assert a["readOnlyHint"] is True and a["destructiveHint"] is False and a["idempotentHint"] is True, tool["name"]


def test_icons_match_server_json(mcp):
    repo = json.loads((ROOT / "server.json").read_text())
    assert repo["icons"] and mcp["server"]["icons"] == repo["icons"]
    assert mcp["server"]["version"] == repo["version"]
    for icon in repo["icons"]:
        name = icon["src"].removeprefix("https://pqcouncil.com/")
        assert (ROOT / "pqcouncil" / "site" / "static" / name).is_file(), name
