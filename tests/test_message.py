import message

def test_7일():
    items = [{"brand": "라운드랩", "name":"독도 토너","left": 7}]
    결과 = message.build_message(items)
    assert 결과 == ("라운드랩 독도 토너", "일주일 남았어요. 아끼지 말고 써주세요!")

def test_14일():
    items = [{"brand": "라운드랩", "name":"독도 토너","left": 14}]
    결과 = message.build_message(items)
    assert 결과 == ("라운드랩 독도 토너", "버릴 시간이 다가오고 있어요.")
    
def test_0일():
    items = [{"brand": "라운드랩", "name":"독도 토너","left": 0}]
    결과 = message.build_message(items)
    assert 결과 == ("라운드랩 독도 토너", "오늘까지예요. 피부를 위해 보내주세요.")
    
   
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
    assert 결과 == ("B 선크림 + 2개", "오늘까지예요. 피부를 위해 보내주세요.")

