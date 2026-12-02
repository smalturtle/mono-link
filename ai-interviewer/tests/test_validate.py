from app.schemas import GradeResult, Reason, Scores
from app.validate import validate, validation_note

FLUFF = (
    "我做过一个很有意义的项目，整体架构比较完整，技术选型也很先进。"
    "我们团队配合默契，我在里面承担了核心职责，推动了方案落地。"
)


def _result(**scores) -> GradeResult:
    raw = Scores(**scores)
    return GradeResult(
        scores=raw.model_copy(),
        scores_raw=raw.model_copy(),
        reasons=[
            Reason(dimension="depth", quote="整体架构比较完整", text="没有具体细节，只有空泛结论"),
            Reason(dimension="structure", quote="不在原文", text="顺序不清"),
        ],
        followup_dimension="relevance",
        followup="你具体做了什么？再说一个数字。",
    )


def test_fluff_depth_capped_and_raw_kept():
    before = _result(structure=3, depth=4, accuracy=3, relevance=3)
    graded = validate(before, FLUFF)
    assert graded.scores.depth <= 2
    assert graded.scores_raw.depth == 4
    note = validation_note(before, graded, FLUFF)
    assert "引用不是原话被丢掉 1 条" in note
    assert "depth 因为「没有具体细节」从 4 压到 2" in note
    assert "追问项从 relevance 改到 depth" in note


def test_bad_quote_is_removed():
    graded = validate(_result(structure=3, depth=4, accuracy=3, relevance=3), FLUFF)
    assert all(reason.quote in FLUFF for reason in graded.reasons)
    assert all(reason.quote != "不在原文" for reason in graded.reasons)


def test_followup_dimension_uses_tie_break():
    graded = validate(_result(structure=2, depth=2, accuracy=4, relevance=3), FLUFF)
    assert graded.followup_dimension == "depth"
    assert graded.followup == "你具体做了什么？"


def test_full_score_dimension_has_no_reason():
    result = _result(structure=5, depth=4, accuracy=5, relevance=5)
    result.reasons.append(Reason(dimension="structure", quote="我做过一个很有意义的项目", text="还行"))
    graded = validate(result, FLUFF)
    assert all(reason.dimension != "structure" for reason in graded.reasons)
