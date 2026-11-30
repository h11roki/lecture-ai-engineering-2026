"""ツールのテスト（LLMもAPIキーも使わない）。"""

import json
from datetime import UTC, datetime, tzinfo

import pytest

from app import tools


def test_glossary_ids_are_unique_and_related_links_exist():
    terms = tools.load_glossary()
    ids = [t["id"] for t in terms]
    assert len(ids) == len(set(ids))
    for t in terms:
        for r in t["related"]:
            assert r in ids, f"{t['id']} の related に存在しない id: {r}"


def test_search_finds_term_by_name_and_alias():
    for query in ["LoRA", "lora", "Low-Rank Adaptation"]:
        hits = json.loads(tools.search_glossary(query))
        assert hits[0]["term"] == "LoRA", query


def test_search_finds_course_specific_term():
    hits = json.loads(tools.search_glossary("lecNN-start"))
    assert hits[0]["term"] == "lecNN-start タグ"


def test_search_limits_number_of_results():
    hits = json.loads(tools.search_glossary("エージェント"))
    assert 1 <= len(hits) <= tools.MAX_RESULTS


def test_search_reports_not_found():
    assert "見つかりませんでした" in tools.search_glossary("存在しない用語xyz")


def test_lecture_summary():
    assert "エージェント" in tools.get_lecture_summary(3)
    assert "まだありません" in tools.get_lecture_summary(99)


def test_quiz_asks_meaning_of_a_term_from_the_lecture():
    quiz = json.loads(tools.make_quiz(2))
    entry = next(t for t in tools.load_glossary() if t["definition"] == quiz["answer"])
    assert entry["lecture"] == 2
    assert quiz["question"] == f"「{entry['term']}」の意味は？"


@pytest.mark.parametrize("lecture", [0, tools.LECTURE_COUNT + 1, 99])
def test_quiz_tells_the_lecture_range_for_a_lecture_that_does_not_exist(lecture):
    message = tools.make_quiz(lecture)
    assert message.startswith(f"第{lecture}回はありません。この講座は第1回から第13回までです。")
    assert "確認問題を作れるのは第1・2・" in message


def test_quiz_tells_which_lectures_have_terms_for_a_lecture_without_terms():
    with_terms = {entry["lecture"] for entry in tools.load_glossary()}
    lecture = max(n for n in range(1, tools.LECTURE_COUNT + 1) if n not in with_terms)
    message = tools.make_quiz(lecture)
    assert message.startswith(f"第{lecture}回の用語は、まだ用語集にありません。")
    assert "確認問題を作れるのは第1・2・" in message


class _ClockAtUtc1530:
    @staticmethod
    def now(tz: tzinfo) -> datetime:
        return datetime(2026, 11, 8, 15, 30, tzinfo=UTC).astimezone(tz)


@pytest.fixture
def clock_at_utc_1530(monkeypatch):
    monkeypatch.setattr(tools, "datetime", _ClockAtUtc1530)


@pytest.mark.usefixtures("clock_at_utc_1530")
def test_learning_log_is_dated_in_japan_time(log_dir):
    assert tools.save_learning_log("LoRA", "低ランク行列だけを学習する") == "learning_log/2026-11-09.md に保存しました。"
    assert [p.name for p in log_dir.iterdir()] == ["2026-11-09.md"]
    assert (log_dir / "2026-11-09.md").read_text(encoding="utf-8").startswith("## 00:30 LoRA\n\n低ランク行列")


@pytest.mark.usefixtures("clock_at_utc_1530")
def test_learning_log_appends_entries_to_the_same_day_file(log_dir):
    tools.save_learning_log("LoRA", "低ランク行列だけを学習する")
    tools.save_learning_log("QLoRA", "量子化したモデルに LoRA をかける")
    [log] = log_dir.iterdir()
    text = log.read_text(encoding="utf-8")
    assert text.index("LoRA\n\n低ランク行列") < text.index("QLoRA\n\n量子化")


@pytest.mark.usefixtures("clock_at_utc_1530")
def test_learning_log_keeps_the_title_on_one_line(log_dir):
    tools.save_learning_log(" LoRA\n補足 ", "本文")
    assert (log_dir / "2026-11-09.md").read_text(encoding="utf-8").startswith("## 00:30 LoRA 補足\n\n本文")


def test_default_question_of_lecture1_is_answerable_from_glossary():
    """第1回の既定の質問（app.ask）は、第3回のエージェントが用語集で正しく答えられること。"""
    from app.ask import DEFAULT_QUESTION

    assert "3レベル" in DEFAULT_QUESTION
    hits = json.loads(tools.search_glossary("3レベル"))
    assert hits[0]["term"] == "宿題の3レベル"
