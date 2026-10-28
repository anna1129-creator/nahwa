from datetime import date
from cosmetics import date_utils
from cosmetics import demo

TODAY = date(2026, 10, 4)

def left_of(item):
    end = date_utils.add_month(date_utils.to_date(item["open_date"]), item["pao_month"])
    return (end - TODAY).days

def test_네개():
    assert len(demo.sample_items(TODAY)) == 4

def test_꽃네단계():
    lefts = [left_of(it) for it in demo.sample_items(TODAY)]
    assert lefts[0] < 0              
    assert 1 <= lefts[1] <= 7    
    assert 8 <= lefts[2] <= 14    
    assert lefts[3] > 14           

def test_칸이모두있는지():
    for it in demo.sample_items(TODAY):
        for key in ("brand", "name", "category", "open_date", "pao_month"):
            assert key in it
