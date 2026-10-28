import os

from content import story

IMG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "static", "img")


def all_cuts():
    return [c for title, cuts in story.STORIES.values() for c in cuts]


def test_컷마다_설명과_그림이_있다():
    for says, picture in all_cuts():
        assert says.strip() and story.images(picture)


def test_만화마다_컷_수():
    assert [len(cuts) for title, cuts in story.STORIES.values()] == [7, 4, 8]


def test_만화에_쓴_그림_파일이_모두_있다():
    names = set(story.images([p for s, p in all_cuts()]) + story.images([cover for href, title, cover in story.episodes()]))
    assert names and all(os.path.exists(os.path.join(IMG_DIR, n + ".svg")) for n in names)


def test_다음_화_순서():
    assert story.next_key("meet") == "cookie"
    assert story.next_key("cookie") == "photo"
    assert story.next_key("photo") is None


def test_고르는_화면은_처음_만화부터_네_편():
    links = [href for href, title, cover in story.episodes()]
    assert links == ["/welcome", "/story/meet", "/story/cookie", "/story/photo"]


def test_그림_조각에는_HTML_이_없다():
    text = repr([p for s, p in all_cuts()]) + repr([s for s, p in all_cuts()])
    assert "<" not in text and ">" not in text
