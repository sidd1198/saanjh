import json
from pathlib import Path

import yaml


def test_feature_graph_and_evidence():
    features = json.loads(Path("feature_list.json").read_text(encoding="utf-8"))
    seen = set()
    passed = set()
    for f in features:
        assert f["id"] not in seen and set(f["depends_on"]) <= seen
        assert f["acceptance"] and f["status"] in {"pending", "passed", "blocked"}
        if f["status"] == "passed":
            assert f["evidence"] and set(f["depends_on"]) <= passed
            passed.add(f["id"])
        seen.add(f["id"])


def test_skills_and_hook_config():
    for suffix in ("setup", "simulation", "review"):
        name = "saanjh-" + suffix
        text = (Path(".agents/skills") / name / "SKILL.md").read_text(encoding="utf-8")
        header = yaml.safe_load(text.split("---", 2)[1])
        assert header["name"] == name and header["description"]
    spec = json.loads(Path(".codex/hooks.json").read_text())["hooks"]
    assert set(spec) == {"Stop", "SessionStart"}
    for event in spec.values():
        cmd = event[0]["hooks"][0]
        assert 0 < cmd["timeout"] <= 40 and cmd["type"] == "command"
        assert "git" in cmd["commandWindows"]
