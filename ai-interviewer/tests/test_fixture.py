import json
from pathlib import Path

from app.schemas import GradeResult
from app.validate import validate

ROOT = Path(__file__).resolve().parents[1]
FLUFF = (ROOT / "data" / "samples" / "fluff.txt").read_text(encoding="utf-8")
FIXTURE = json.loads((ROOT / "tests" / "fixtures" / "grade-fluff.json").read_text(encoding="utf-8"))


def test_real_fluff_grade_passes_validator():
    graded = validate(GradeResult(**FIXTURE), FLUFF)
    assert graded.scores.depth <= 2
    assert graded.reasons
    assert all(reason.quote in FLUFF for reason in graded.reasons)


def test_real_fluff_with_inflated_depth_is_capped():
    inflated = GradeResult(**FIXTURE)
    inflated.scores.depth = 4
    graded = validate(inflated, FLUFF)
    assert graded.scores.depth <= 2
