from cosmetics import category

def test_마스카라():
    assert category.guess_pao("마스카라·아이라이너") == 3

def test_립():
    assert category.guess_pao("립") == 6

def test_기타():
    assert category.guess_pao("기타") == 3

def test_안고름():
    assert category.guess_pao(None) is None
