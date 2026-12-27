"""Drives the real server over stdio, as Claude Code does, against an isolated data folder."""
import asyncio, json, os, sys
import pytest
from mcp import Client, StdioServerParameters
from studio.core import ROOT

def talk(tmp, role, *calls):
    async def go():
        p = StdioServerParameters(command=sys.executable, args=["-m", "studio.mcp_server", "--role", role], env={**os.environ, "STUDIO_DATA": str(tmp), "PYTHONPATH": str(ROOT)})
        async with Client(p) as c:
            names = {t.name for t in (await c.list_tools()).tools}
            return names, [await c.call_tool(n, a) for n, a in calls]
    return asyncio.run(asyncio.wait_for(go(), 60))
text = lambda r: " ".join(getattr(c, "text", "") for c in r.content)

def test_critic_reads_and_files_but_cannot_build(tmp_path):
    names, (script, bad, filed, listed, nope) = talk(tmp_path, "critic", ("read_script", {"production": "elevator"}), ("read_script", {"production": "../../x"}),
        ("report_defect", {"production": "elevator", "version": "test", "severity": "minor", "seconds": 1, "description": "d", "fix": "f"}), ("list_defects", {"production": "elevator"}), ("render_stills", {"production": "elevator", "shot": "hook", "moments": [0]}))
    assert "report_defect" in names and not names & {"render_stills", "blender_api", "record_verdict"}
    assert "Otis" in text(script) and bad.is_error and not filed.is_error and "ouvert" in text(listed) and nope.is_error

def test_builder_validates_input_and_nobody_can_resume_or_publish(tmp_path):
    names, (inj, shot) = talk(tmp_path, "builder", ("blender_api", {"identifier": "x; import os"}), ("render_stills", {"production": "elevator", "shot": "nope", "moments": [0]}))
    assert inj.is_error and "dotted identifier" in text(inj) and shot.is_error and "available" in text(shot) and "report_defect" not in names
    from studio.mcp_server import ROLES
    assert not [t for r in ROLES.values() for t in r if any(w in t for w in ("resume", "publish", "exec", "upload"))]

def test_stop_from_agent_reaches_the_pipeline(tmp_path, monkeypatch):
    from studio import core
    talk(tmp_path, "scout", ("emergency_stop", {"reason": "test"})); monkeypatch.setattr(core, "DATA", tmp_path)
    with pytest.raises(core.Stopped): core.checkpoint()

def test_untrusted_text_is_flattened():
    from studio.connectors import clean
    assert clean("a\n\nb\x1b[31m\u202e c" + "x" * 500).startswith("a b[31m c") and len(clean("x" * 500)) == 160
