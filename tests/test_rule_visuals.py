"""Check all rule illustrations are present, consistent and integrated."""
import json
from pathlib import Path
from PIL import Image
import pytest
from dba_games import nyakuza,sheriff,peanuts

ROOT=Path(__file__).resolve().parents[1]

@pytest.mark.parametrize("game",[nyakuza.GAME,sheriff.GAME,peanuts.GAME])
def test_rule_visual_manifest(game):
    gid=game["id"]
    manifest=ROOT/"assets"/"rules"/gid/"manifest.json"
    records=json.loads(manifest.read_text(encoding="utf-8"))
    assert 3<=len(records)<=6
    assert len({r["file"] for r in records})==len(records)
    assert "overview" in {r["after"] for r in records}
    assert len({r["after"] for r in records})>=3
    assert all(r["after"] in {"overview",*(x["title"] for x in game["rules"])} for r in records)
    for r in records:
        path=ROOT/r["file"]
        assert path.is_relative_to(ROOT/"assets"/"rules"/gid)
        assert path.is_file() and path.stat().st_size<3*1024*1024
        assert r["source"].startswith("https://")
        assert r["kind"] in {"official excerpt","schematic","ai concept"}
        assert any("\u4e00"<=x<="\u9fff" for x in r["caption"])
        if r["kind"]=="ai concept":
            assert len(r["callouts"])>=4
            assert all(0<c["x"]<100 and 0<c["y"]<100 and c["label"] for c in r["callouts"])
        with Image.open(path) as image:
            assert image.width>=350 and image.height>=120
            image.verify()
