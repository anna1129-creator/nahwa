import vision

def test_빈칸채우기():
    old = {"brand": "밀크터치", "name": "콜라겐 크림", "pao_month": None}
    new = {"brand": None, "name": None, "pao_month": 12}
    result = vision.merge_read(old,new)
    assert result == {"brand": "밀크터치", "name": "콜라겐 크림", "pao_month": 12}

def test_빈칸돌려주기():
    read = {"brand": "밀크터치", "name": "크림", "pao_month": 12}
    result = vision.missing_fields(read)
    assert result == []