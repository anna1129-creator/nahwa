from notify import message

def test_7일():
    items = [{"brand": "라운드랩", "name":"독도 토너","left": 7}]
    결과 = message.build_message(items)
    assert 결과 == ("라운드랩 독도 토너", "사용기한이 일주일 남았어요. 아끼지 말고 써 주세요!")

def test_14일():
    items = [{"brand": "라운드랩", "name":"독도 토너","left": 14}]
    결과 = message.build_message(items)
    assert 결과 == ("라운드랩 독도 토너", "사용기한이 2주 남았어요.")
    
def test_0일():
    items = [{"brand": "라운드랩", "name":"독도 토너","left": 0}]
    결과 = message.build_message(items)
    assert 결과 == ("라운드랩 독도 토너", "오늘이 사용기한 마지막 날이에요. 피부를 위해 내일부터는 쓰지 마세요.")
    
   
def test_5일():
    items = [{"brand": "라운드랩", "name":"독도 토너","left": 5}]
    결과 = message.build_message(items)
    assert 결과 is None

def test_여러개():
    items = [{"brand": "A", "name": "크림", "left": 14},
             {"brand": "B", "name": "선크림", "left": 0},
             {"brand": "C", "name": "토너", "left": 5},
             {"brand": "D", "name": "마스카라", "left": 7}]
    결과 = message.build_message(items)
    assert 결과 == ("B 선크림 + 2개", "오늘이 사용기한 마지막 날이에요. 피부를 위해 내일부터는 쓰지 마세요.")

def test_다음알림_20일남음():
    assert message.next_alarm(20) == (6, "사용기한이 2주 남았어요.")

def test_다음알림_오늘이_알림날():
    assert message.next_alarm(14) == (0, "사용기한이 2주 남았어요.")

def test_다음알림_5일남음():
    assert message.next_alarm(5) == (5, "오늘이 사용기한 마지막 날이에요. 피부를 위해 내일부터는 쓰지 마세요.")

def test_다음알림_지난것은_없음():
    assert message.next_alarm(-1) is None

