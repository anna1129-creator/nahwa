import os
from content import quiz

IMG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "static", "img")


def beauty(real, simple):
    """실속 쪽 질문 다섯 개 중 real 개, 심플 쪽 질문 다섯 개 중 simple 개를 A 로 고른 답"""
    answers = ["B"] * 10
    for i in quiz.REAL[:real]:
        answers[i] = "A"
    for i in quiz.SIMPLE[:simple]:
        answers[i] = "A"
    return "".join(answers)


def test_두_축이_질문_열_개를_한_번씩_나눠_가진다():
    assert sorted(quiz.REAL + quiz.SIMPLE) == list(range(10))


def test_전부_A_는_알뜰_핑구_전부_B_는_수집가_여우():
    assert quiz.beauty_result("A" * 10) == "pingu"
    assert quiz.beauty_result("B" * 10) == "fox"


def test_실속이고_심플이면_더_뚜렷한_쪽():
    assert quiz.beauty_result(beauty(5, 3)) == "pingu"
    assert quiz.beauty_result(beauty(3, 5)) == "bear"
    assert quiz.beauty_result(beauty(4, 4)) == "pingu"       # 비기면 실속 쪽


def test_실속이고_맥시멀이면_토끼_아니면_다람쥐():
    assert quiz.beauty_result(beauty(5, 2)) == "rabbit"
    assert quiz.beauty_result(beauty(3, 0)) == "squirrel"


def test_감성이고_심플이면_냥이_아니면_사막여우():
    assert quiz.beauty_result(beauty(0, 3)) == "cat"
    assert quiz.beauty_result(beauty(2, 5)) == "fennec"


def test_감성이고_맥시멀이면_여우_아니면_까치():
    assert quiz.beauty_result(beauty(0, 2)) == "fox"
    assert quiz.beauty_result(beauty(2, 0)) == "magpie"


def test_여덟_캐릭터가_모두_나올_수_있다():
    seen = {quiz.beauty_result(beauty(r, s)) for r in range(6) for s in range(6)}
    assert seen == set(quiz.BEAUTY_RESULTS)


def test_찰떡궁합은_서로를_가리킨다():
    for name, info in quiz.BEAUTY_RESULTS.items():
        assert quiz.BEAUTY_RESULTS[info[4]][4] == name


def test_패션은_A_개수로_정한다():
    def pick(a):
        return quiz.fashion_result("A" * a + "B" * (12 - a))
    assert [pick(12), pick(9)] == ["minimal", "minimal"]
    assert [pick(8), pick(6)] == ["casual", "casual"]         # 6대 6 은 A 쪽
    assert [pick(5), pick(4)] == ["trend", "trend"]
    assert [pick(3), pick(0)] == ["scene", "scene"]


def test_이상한_답은_받지_않는다():
    assert quiz.valid("beauty", "AB" * 5)
    assert not quiz.valid("beauty", "A" * 9)
    assert not quiz.valid("beauty", "A" * 9 + "C")
    assert not quiz.valid("fashion", "A" * 10)
    assert not quiz.valid("nope", "A" * 10)


def test_티켓은_받은_것과_바꾼_것에서_쓴_것을_뺀다():
    assert quiz.tickets(1, 0, 0) == 1
    assert quiz.tickets(1, 2, 1) == 2
    assert quiz.tickets(1, 0, 3) == 0        # 음수가 되지 않는다


def test_결과마다_꾸민_나화몬_그림이_있다():
    for title, tag, questions, results, cover in quiz.TESTS.values():
        for name in list(results) + [c[2:] for c in cover]:
            assert os.path.exists(os.path.join(IMG_DIR, f"q_{name}.svg")), name
