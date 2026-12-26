from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import analyse_dose as AD


def test_verdict_bracket():
    assert AD.verdict_bracket((0.25, 0.35)) == "met"
    assert AD.verdict_bracket((0.05, 0.15)) == "not met"
    assert AD.verdict_bracket((0.45, 0.6)) == "not met"
    assert AD.verdict_bracket((0.14, 0.46)).startswith("not resolved")
    assert AD.verdict_bracket(None).startswith("not met")
