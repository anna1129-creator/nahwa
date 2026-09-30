TEXT = {14: "버릴 시간이 다가오고 있어요.",
        7: "일주일 남았어요. 아끼지 말고 써주세요!",
        0: "오늘까지예요. 피부를 위해 보내주세요."}

def build_message(items):
    need_alarm = []
    for item in items:
        if item['left'] in TEXT:
            need_alarm.append(item)
    if not need_alarm:
        return None

    hurry = need_alarm[0]
    for item in need_alarm:
        if item['left'] < hurry['left']:
            hurry = item
    title = f"{hurry['brand']} {hurry['name']}"
    if len(need_alarm) > 1:
        title = title + f" + {len(need_alarm) -1}개"
    body = TEXT[hurry['left']]
    return (title, body)