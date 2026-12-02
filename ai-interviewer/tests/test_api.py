from fastapi.testclient import TestClient

import app.main as main
from app.schemas import GradeResult, Reason, Scores

client = TestClient(main.app)


def _fake_grade(stem: str, answer: str) -> GradeResult:
    scores = Scores(structure=3, depth=2, accuracy=3, relevance=4)
    return GradeResult(
        scores=scores,
        scores_raw=scores.model_copy(),
        reasons=[Reason(dimension="depth", quote=answer[:4], text=stem)],
        followup_dimension="depth",
        followup="你具体做了什么？",
    )


def test_grade_ok(monkeypatch):
    monkeypatch.setattr(main, "grade_answer", _fake_grade)
    response = client.post("/api/v1/grade", json={"questionCode": "introduce-project", "answer": "我做过一个项目"})
    assert response.status_code == 200
    body = response.json()
    assert body["followup_dimension"] == "depth"
    assert body["reasons"][0]["text"] == "介绍一个项目"


def test_unknown_question_code(monkeypatch):
    monkeypatch.setattr(main, "grade_answer", _fake_grade)
    response = client.post("/api/v1/grade", json={"questionCode": "nope", "answer": "我做过一个项目"})
    assert response.status_code == 404


def test_empty_answer(monkeypatch):
    monkeypatch.setattr(main, "grade_answer", _fake_grade)
    response = client.post("/api/v1/grade", json={"questionCode": "introduce-project", "answer": "  "})
    assert response.status_code == 400
