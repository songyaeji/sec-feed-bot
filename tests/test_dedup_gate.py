"""카드 최종 중복 게이트 — LLM 출력 정규화(librarian)와 적용 로직
(digest_select) 테스트. LLM 호출은 전부 모킹(오프라인 안전).

이 게이트가 막는 것: 제목 토큰이 갈리면 _dedup_similar가 놓치는 같은 날
교차 소스 중복(NO.19 중복 카드). 날짜를 넘는 중복은 published_ledger가 맡는다.
"""
import os
import sys
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import digest_select  # noqa: E402
import librarian  # noqa: E402


def _item(item_id, title, importance=3, summary="본문 요약이 충분히 길다."):
    return {"id": item_id, "title": title, "importance": importance,
            "summary": summary, "url": f"https://example.com/{item_id}"}


# --- _clean_dedup_groups: LLM 출력 정규화 -----------------------------------

def test_clean_drops_singletons_and_out_of_range():
    got = librarian._clean_dedup_groups([[1, 2], [3], [9, 10], []], 5)
    assert got == [[1, 2]]


def test_clean_assigns_each_index_to_one_group_only():
    # 2가 두 묶음에 걸치면 앞선 묶음이 가져간다 — 안 그러면 대표 선정이 갈린다
    got = librarian._clean_dedup_groups([[1, 2], [2, 3]], 4)
    assert got == [[1, 2]]


def test_clean_rejects_bools_and_non_ints():
    # True는 파이썬에서 int 서브클래스 — 1번 항목으로 오인되면 안 된다
    assert librarian._clean_dedup_groups([[True, "2", None]], 4) == []


def test_clean_rejects_excessive_grouping():
    """'전부 같은 사건' 판정은 폐기 — 신뢰 불가 피드 입력의 카드 비우기 방어."""
    assert librarian._clean_dedup_groups([[1, 2, 3, 4, 5, 6]], 6) is None


def test_clean_accepts_at_threshold():
    # 6건 중 3건 삭제 = 정확히 상한(50%) — 폐기 아님
    assert librarian._clean_dedup_groups([[1, 2], [3, 4], [5, 6]], 6) == \
        [[1, 2], [3, 4], [5, 6]]


def test_clean_handles_non_list_payload():
    assert librarian._clean_dedup_groups({"groups": []}, 3) is None
    assert librarian._clean_dedup_groups(None, 3) is None


# --- dedup_gate: 호출 경계 --------------------------------------------------

def test_gate_skips_without_token():
    items = [_item("a", "A"), _item("b", "B")]
    with mock.patch.dict(os.environ, {}, clear=False):
        os.environ.pop("CLAUDE_CODE_OAUTH_TOKEN", None)
        assert librarian.dedup_gate(items) is None


def test_gate_skips_single_item():
    # 1건이면 비교 대상이 없다 — LLM 콜 낭비 금지
    with mock.patch.object(librarian, "_run_claude_json") as run:
        assert librarian.dedup_gate([_item("a", "A")]) is None
        run.assert_not_called()


def test_gate_parses_groups_and_uses_dedup_model():
    proc = mock.Mock(returncode=0, stdout='{"structured_output": {"groups": [[1,2]]}}',
                     stderr="")
    items = [_item("a", "A"), _item("b", "B"), _item("c", "C")]
    with mock.patch.dict(os.environ, {"CLAUDE_CODE_OAUTH_TOKEN": "t"}), \
            mock.patch.object(librarian, "_run_claude_json",
                              return_value=proc) as run:
        assert librarian.dedup_gate(items) == [[1, 2]]

    args = run.call_args[0][0]
    assert args == ["--model", librarian.DEDUP_MODEL,
                    "--json-schema", librarian._DEDUP_SCHEMA]
    # 신뢰 불가 입력을 다루는 콜 — 도구를 하나도 주지 않는다(인젝션 표면)
    assert "--allowedTools" not in args


def test_gate_fails_open_on_bad_output():
    proc = mock.Mock(returncode=0, stdout="not json", stderr="")
    items = [_item("a", "A"), _item("b", "B")]
    with mock.patch.dict(os.environ, {"CLAUDE_CODE_OAUTH_TOKEN": "t"}), \
            mock.patch.object(librarian, "_run_claude_json", return_value=proc):
        assert librarian.dedup_gate(items) is None


# --- _apply_dedup_groups: 대표 선정 -----------------------------------------

def test_apply_keeps_highest_importance_per_group():
    items = [_item("a", "A", importance=2), _item("b", "B", importance=5),
             _item("c", "C", importance=4)]
    kept = digest_select._apply_dedup_groups(items, [[1, 2]])
    assert [it["id"] for it in kept] == ["b", "c"]


def test_apply_preserves_input_order():
    items = [_item(x, x.upper(), importance=i)
             for i, x in enumerate("abcd", start=1)]
    kept = digest_select._apply_dedup_groups(items, [[1, 4], [2, 3]])
    # 각 묶음 대표: d(importance 4), c(3) — 원래 순서 유지
    assert [it["id"] for it in kept] == ["c", "d"]


def test_apply_does_not_mutate_input():
    items = [_item("a", "A"), _item("b", "B", importance=5)]
    digest_select._apply_dedup_groups(items, [[1, 2]])
    assert [it["id"] for it in items] == ["a", "b"]


# --- 순위 점수·취약점 권고 소스 (2026-11-20, 백필 폐지와 함께 도입) --------

CFG = {
    "source_weights": {"개인정보보호위원회": 50, "CISA Advisories": -80},
    "vuln_advisory_sources": ["CISA Advisories"],
}


def test_rank_score_applies_source_weight():
    policy = {"source": "개인정보보호위원회", "category": "news"}
    advisory = {"source": "CISA Advisories", "category": "critical"}
    # critical +40 휴리스틱이 있어도 가중치로 정책 소스보다 아래로 간다
    assert digest_select._rank_score(policy, CFG) > digest_select._rank_score(advisory, CFG)


def test_rank_score_ignores_bad_weight():
    cfg = {"source_weights": {"X": "많이"}}
    assert digest_select._rank_score({"source": "X"}, cfg) == 0


def test_vuln_source_detection():
    assert digest_select._is_vuln_source({"source": "CISA Advisories"}, CFG)
    assert not digest_select._is_vuln_source({"source": "보안뉴스"}, CFG)
    assert not digest_select._is_vuln_source({"source": "CISA Advisories"}, {})


def test_advisory_source_statement_follows_librarian():
    """2026-12-16 NO.162: CISA 피드의 G7 공동성명이 CVE 코너에 실렸다."""
    force = digest_select._advisory_forces_vuln
    g7 = {"source": "CISA Advisories",
          "url": "https://www.cisa.gov/resources-tools/resources/g7-cybersecurity-working-group-statement",
          "title": "G7 Cybersecurity Working Group Statement on SMEs",
          "summary": "This joint statement recognizes the role SMEs play."}
    assert not force(g7, CFG, "institution")
    assert force(g7, CFG, "vuln")
    assert force(g7, CFG, None)
    ics = {"source": "CISA Advisories",
           "url": "https://www.cisa.gov/news-events/ics-advisories/icsa-26-350-01",
           "title": "Siemens SIMATIC", "summary": ""}
    assert force(ics, CFG, "institution")
    cve = {"source": "CISA Advisories", "url": "https://x", "title": "Acme",
           "summary": "fixes CVE-2026-1234"}
    assert force(cve, CFG, "incident")
    assert not force({"source": "보안뉴스", "summary": "CVE-2026-1234"}, CFG, "incident")


def test_backfill_is_gone():
    """원문 그대로 카드를 채우던 백필은 폐지됐다 — 되살아나면 영어·원문
    카드가 다시 나간다(2026-11-20 사용자 보고 4·6번)."""
    assert not hasattr(digest_select, "_backfill_news")
