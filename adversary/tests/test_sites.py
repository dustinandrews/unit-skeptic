"""AST site enumeration: Compare/BoolOp/call-arg/constant -> Site (char start/end, text, kind)."""
import pytest

from adversary.sites import find_sites


SAMPLE = (
    "def f(a, b, n):\n"
    "    if a == b and n > 0:\n"
    "        return a\n"
    "    return round(n / 2)\n"
)


def test_enumerates_compare_and_boolop():
    sites = find_sites(SAMPLE)
    kinds = [s["kind"] for s in sites]
    assert "Compare" in kinds
    assert "BoolOp" in kinds


def test_site_has_correct_offsets_and_text():
    sites = find_sites(SAMPLE)
    compare = [s for s in sites if s["kind"] == "Compare"][0]
    assert compare["text"] == "a == b"
    assert SAMPLE[compare["start"]:compare["end"]] == compare["text"]


def test_site_offsets_include_preceding_lines():
    sites = find_sites(SAMPLE)
    # "n > 0" lives on line 2, so its start must account for the full first line.
    n_compare = [s for s in sites if "n > 0" in s["text"]]
    assert n_compare
    assert n_compare[0]["start"] >= len("def f(a, b, n):\n")
    # And the offset points exactly at the source text.
    s = n_compare[0]
    assert SAMPLE[s["start"]:s["end"]] == s["text"]


def test_no_sites_in_empty_source():
    assert find_sites("") == []


def test_no_sites_when_none_present():
    assert find_sites("x = 1 + 2\n") == []


def test_op_sites_match_exact_comparison_operators():
    """Each Compare emits exact Op sites; wrong op_node/sym matching must not fire."""
    for src, expected_op in [
        ("a < b\n", "<"),
        ("a == b\n", "=="),
        ("a in b\n", "in"),
        ("a not in b\n", "not in"),
        ("a is not b\n", "is not"),
    ]:
        ops = [s for s in find_sites(src) if s["kind"] == "Op"]
        assert [s["text"] for s in ops] == [expected_op]
        assert src[ops[0]["start"]:ops[0]["end"]] == expected_op


def test_const_sites_numeric_only_and_exclude_bool_and_strings():
    """Const sites include int/float inside Compare/BoolOp/Call, never bool or str."""
    assert [s["text"] for s in find_sites("f(42)\n") if s["kind"] == "Const"] == ["42"]
    assert [s for s in find_sites("f('hello')\n") if s["kind"] == "Const"] == []
    assert [s for s in find_sites("f(True)\n") if s["kind"] == "Const"] == []
