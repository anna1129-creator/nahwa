import os
import re
from content import story

IMG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "static", "img")


def all_cuts():
    return [c for title, cuts in story.STORIES.values() for c in cuts]


def test_컷마다_설명과_그림이_있다():
    for says, picture in all_cuts():
        assert says.strip() and "<img" in picture


def test_만화마다_컷_수():
    assert [len(cuts) for title, cuts in story.STORIES.values()] == [7, 4, 8]


def test_만화에_쓴_그림_파일이_모두_있다():
    html = "".join(p for s, p in all_cuts()) + "".join(cover for href, title, cover in story.episodes())
    names = set(re.findall(r'src="/static/img/([^"]+)"', html))
    assert names and all(os.path.exists(os.path.join(IMG_DIR, n)) for n in names)


def test_다음_화_순서():
    assert story.next_key("meet") == "cookie"
    assert story.next_key("cookie") == "photo"
    assert story.next_key("photo") is None


def test_고르는_화면은_처음_만화부터_네_편():
    links = [href for href, title, cover in story.episodes()]
    assert links == ["/welcome", "/story/meet", "/story/cookie", "/story/photo"]


def test_상자_날짜는_2년_뒤():
    from datetime import date
    assert story.box_date().startswith(str(date.today().year + 2) + ".")
