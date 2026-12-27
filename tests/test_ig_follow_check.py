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


def test_load_html_export(tmp_path):
    from ig_follow_check import load_usernames as load
    file = tmp_path / "followers.html"
    file.write_text('<a href="https://www.instagram.com/alice">alice</a>'
                    '<a href="https://www.instagram.com/explore/">Explore</a>')
    assert load(file) == {"alice"}


def test_compare_snapshots():
    from ig_follow_check import compare_snapshots
    result = compare_snapshots({"a", "b"}, {"b", "c"})
    assert result == {"new_followers": ["c"], "unfollowed_you": ["a"]}


def test_html_report(tmp_path):
    from ig_follow_check import compare, write_html_report
    out = tmp_path / "report.html"
    write_html_report(compare({"a"}, {"a", "b"}), 1, 2, out)
    text = out.read_text()
    assert "@b" in text and "Not following you back (1)" in text
