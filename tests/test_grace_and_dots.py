"""Embellishment table and dot placement, with made-up music."""

import re

import pytest

from bww_abc import convert
from bww_abc.grace_notes import GRACE
from bww_abc.grace_reverse import embellishment_tokens

GOLD = "Bagpipe Music Writer Gold:1.0\r\n"


def music(body: str) -> str:
    out = convert(GOLD + body)
    return out[out.index("K:"):].split("\n", 1)[1].replace(" ", "")


@pytest.mark.parametrize("token, note, want", [
    ("otro", "B_4", "{BGdG}B2"), ("gotro", "B_4", "{gBGdG}B2"), ("totro", "B_4", "{aBGdG}B2"),
    ("odro", "C_4", "{cGdG}c2"), ("godro", "C_4", "{gcGdG}c2"), ("todro", "C_4", "{acGdG}c2"),
    ("adeda", "D_4", "{dGeG}d2"), ("gadeda", "D_4", "{gdGeG}d2"), ("tadeda", "D_4", "{adGeG}d2"),
    ("pele", "E_4", "{gefeA}e2"),
])
def test_grace_group(token, note, want, capsys):
    assert want in music(f"& sharpf sharpc 2_4 {token} {note} LA_4 !I\n")
    assert "not recognised" not in capsys.readouterr().err


def test_half_and_thumb_groups_match_the_g_gracenote_group():
    # hXXX = gXXX without its first gracenote; tXXX = the same starting on high A
    for base in ("pela pelb pelc peld pele pelf").split() + [
            f"st{n}{p}" for n in "23" for p in ("la", "b", "c", "d", "e", "f")]:
        full = GRACE.get(base if base.startswith("pel") else "g" + base)
        if not full:
            continue
        assert GRACE["h" + base] == full[1:], base
        assert GRACE["t" + base] == "a" + full[1:], base


def test_table_holds_only_playable_letters():
    assert [t for t, g in GRACE.items() if not re.fullmatch(r"([A-Ga-gH]\d?)+", g)] == []


@pytest.mark.parametrize("group, note, want", [
    ("BGdG", "B", "hgrpb"), ("gcGdG", "c", "ggrpc"), ("acGdG", "c", "tgrpc"), ("gefeA", "e", "pele"),
])
def test_back_to_bww(group, note, want):
    assert embellishment_tokens(group, note) == ([want], None)


def test_dot_after_tie_end(capsys):
    m = music("& sharpf sharpc 4_4 ^ts E_2 E_4 ^te 'e LA_8 !I\n")
    assert "e4-e3A" in m and m.count("-") == 1
    assert "not recognised" not in capsys.readouterr().err


def test_dot_after_tie_end_two_letter_note():
    assert "A2-A3B" in music("& sharpf sharpc 3_4 ^ts LA_4 LA_4 ^te 'la B_8 !I\n")


def test_same_dot_twice_is_a_double_dot(capsys):
    twice = music("& sharpf sharpc 2_4 D_4 'd 'd LA_16 !I\n")
    assert "d7/A/" in twice.replace(" ", "")
    assert twice == music("& sharpf sharpc 2_4 D_4 ''d LA_16 !I\n")
    assert "d3A/" in music("& sharpf sharpc 2_4 D_4 'd LA_16 !I\n").replace(" ", "")
    assert "not recognised" not in capsys.readouterr().err
