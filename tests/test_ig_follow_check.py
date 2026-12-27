import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ig_follow_check import compare, load_usernames


def test_compare():
    result = compare({"a", "b", "c"}, {"b", "c", "d"})
    assert result["mutual"] == ["b", "c"]
    assert result["not_following_back"] == ["d"]
    assert result["fans"] == ["a"]


def test_load_instagram_json(tmp_path):
    data = [
        {"title": "", "string_list_data": [{"href": "https://www.instagram.com/alice", "value": "alice"}]},
        {"title": "", "string_list_data": [{"href": "https://www.instagram.com/bob", "value": "bob"}]},
    ]
    file = tmp_path / "followers_1.json"
    file.write_text(json.dumps(data))
    assert load_usernames(file) == {"alice", "bob"}


def test_load_text(tmp_path):
    file = tmp_path / "following.txt"
    file.write_text("@Alice\nbob, carol\n")
    assert load_usernames(file) == {"alice", "bob", "carol"}
