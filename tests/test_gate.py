"""第8回: 品質ゲートのテスト（APIキー不要）。

FunctionModel は、決めたとおりに応答する偽モデル。1回目は検索を呼び、2回目に回答を返す。
回答に出典があるかどうかで、ゲートの判定が変わることを確かめる。
"""

import json

import pytest
from pydantic_ai.messages import ModelResponse, TextPart, ToolCallPart, ToolReturnPart
from pydantic_ai.models.function import FunctionModel

from app import agent as agent_module
from app import gate

HIT = {"page_id": "lec02-main-p052", "lecture": 2, "page": 52, "content": "元の重みは固定し、差分だけを学習する"}
CASE = {"id": "lec02-lora", "question": "LoRAは何を固定しますか？", "expect_lecture": 2}


def fake_model(answer: str) -> FunctionModel:
    def respond(messages, info):
        searched = any(isinstance(p, ToolReturnPart) for m in messages for p in m.parts)
        if not searched:
            return ModelResponse(parts=[ToolCallPart("search_materials", {"query": "LoRA"})])
        return ModelResponse(parts=[TextPart(answer)])

    return FunctionModel(respond)


def test_citation_rule():
    searched, pages = ["search_materials"], {(2, 52)}
    assert gate.check_answer("元の重みは固定します（第2回・PDF p.52）", searched, [], 2, pages)["citation"]
    assert gate.check_answer("第2回 PDF p.51, p.52 を参照", searched, [], 2, pages)["expected_lecture"]
    checks = gate.check_answer("元の重みは固定します。", searched, [], 2, pages)
    assert not checks["citation"] and not checks["expected_lecture"]
    assert not gate.check_answer("（第3回・PDF p.12）", searched, [], 2, pages)["expected_lecture"]


@pytest.mark.parametrize(("answer", "expected"), [
    pytest.param("固定します（第2回・PDF p.52）", True, id="取得したページ"),
    pytest.param("固定します（第2回・PDF p.99）", False, id="検索していないページ"),
    pytest.param("固定します（第2回・PDF p.51, p.52）", True, id="複数ページがすべて取得済み"),
    pytest.param("固定します（第2回・PDF p.51, 52）", True, id="2つ目のpを省略"),
    pytest.param("固定します（第2回・PDF p.52, p.99）", False, id="複数ページの一部が未取得"),
    pytest.param("固定します（第2回・PDF p.52）。補足（第2回・PDF p.99）", False, id="別々の出典の一部が未取得"),
    pytest.param("固定します（第3回・PDF p.52）", False, id="ページ番号は同じでも回が違う"),
    pytest.param("第2回・PDF p.52、3つ目の手順で固定します", True, id="出典の後ろの本文の数字はページではない"),
    pytest.param("第2回・PDF p.52、1、2、3 の順に固定します", True, id="出典の後ろの数字の列もページではない"),
    pytest.param("第2回・PDF p.52、3）次に固定します", True, id="括弧で始まらない出典の後ろの番号はページではない"),
    pytest.param("第2回・PDF p.52, 99\n次の手順", False, id="行末の2つ目のページも見る"),
    pytest.param("固定します（第2回・PDF p.51, 52, 99）", False, id="3つ目のページも見る"),
    pytest.param("**第2回・PDF p.51, 99**", False, id="太字の出典のページも見る"),
    pytest.param("第2回・PDF p.52，99．", False, id="全角の句点で終わる出典のページも見る"),
    pytest.param("第2回・PDF p.51, p.99 など", False, id="pを付けたページは後ろが何でも見る"),
    pytest.param("（第2回・PDF p.51・p.99）", False, id="中黒で区切ったページも見る"),
    pytest.param("第2回・PDF p.52, 0.1 の学習率で固定します", True, id="出典の後ろの小数はページではない"),
    pytest.param("第2回・PDF p.52、\n1. 最初に固定します", True, id="次の行の番号はページではない"),
    pytest.param("（出典：第2回・PDF p.51, 99）", False, id="括弧の中のラベルの後ろの出典のページも見る"),
    pytest.param("第2回・PDF p.51, 99、第2回・PDF p.52", False, id="次の出典の前のページも見る"),
    pytest.param("固定します。", True, id="出典がなければ、このルールでは落とさない"),
])
def test_cited_pages_must_have_been_retrieved(answer, expected):
    checks = gate.check_answer(answer, ["search_materials"], [], 2, {(2, 51), (2, 52)})
    assert checks["cited_pages_retrieved"] is expected


def test_case_fails_when_cited_page_was_not_retrieved(monkeypatch):
    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [HIT])
    r = gate.run_case(agent_module.agent, CASE, fake_model("元の重みは固定します（第2回・PDF p.99）"))
    assert not r["passed"]
    assert r["checks"]["citation"] and r["checks"]["expected_lecture"]
    assert not r["checks"]["cited_pages_retrieved"]


def test_case_passes_with_citation(monkeypatch):
    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [HIT])
    r = gate.run_case(agent_module.agent, CASE, fake_model("元の重みは固定します（第2回・PDF p.52）"))
    assert r["passed"]
    assert r["searches"] == 1 and r["requests"] == 2
    assert r["retrieved"] == [(2, 52)]


def test_case_result_can_be_saved_as_json(monkeypatch):
    """結果は MLflow とベースラインのファイルに JSON で保存する。保存できない型が混ざらないこと。"""
    from decimal import Decimal

    from pydantic_ai.usage import RunUsage

    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [HIT])
    monkeypatch.setattr(RunUsage, "cost", property(lambda self: Decimal("0.000123")), raising=False)
    r = gate.run_case(agent_module.agent, CASE, fake_model("元の重みは固定します（第2回・PDF p.52）"))
    assert r["cost_usd"] == 0.000123
    metrics = gate.summarize([[r], [r]])
    assert metrics["latency_sec_median"] <= metrics["latency_sec_max"]
    json.dumps({"rounds": [[r]], "metrics": metrics})


def test_case_fails_without_citation(monkeypatch):
    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [HIT])
    r = gate.run_case(agent_module.agent, CASE, fake_model("元の重みは固定します。"))
    assert not r["passed"]
    assert not r["checks"]["citation"] and r["checks"]["searched"]


def test_search_error_is_detected(monkeypatch):
    def broken(*args, **kwargs):
        raise FileNotFoundError("検索DBがありません。")

    monkeypatch.setattr("app.retrieval.search", broken)
    r = gate.run_case(agent_module.agent, CASE, fake_model("（第2回・PDF p.52）"))
    assert not r["checks"]["no_search_error"] and not r["passed"]


def test_fingerprint_detects_instruction_change(monkeypatch):
    config = gate.load_gate_config()
    before = gate.fingerprint(agent_module, config)
    monkeypatch.setattr(agent_module, "INSTRUCTIONS", agent_module.INSTRUCTIONS + "- 口調はていねいにする。\n")
    after = gate.fingerprint(agent_module, config)
    assert gate.changed_categories(after, before) == ["指示"]


def test_fingerprint_detects_rule_change(monkeypatch):
    config = gate.load_gate_config()
    before = gate.fingerprint(agent_module, config)
    monkeypatch.setattr(gate, "cited_pages", lambda answer: set())
    after = gate.fingerprint(agent_module, config)
    assert gate.changed_categories(after, before) == ["物差し（判定のルール）"]


def test_regression_cases_are_well_formed():
    """ゲートを守るテスト。退行ケースの形が崩れたら、段階0で止まる。"""
    config = gate.load_gate_config()
    assert config["eval_set_version"].startswith("v")
    cases = gate.load_cases(config)
    assert cases
    ids = [c["id"] for c in cases]
    assert len(ids) == len(set(ids)), "id が重複しています"
    for c in cases:
        assert c["question"].strip()
        assert isinstance(c["expect_lecture"], int) and 1 <= c["expect_lecture"] <= 13
    json.dumps(cases, ensure_ascii=False)
