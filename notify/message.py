TEXT = {14: "버릴 시간이 다가오고 있어요.",
        7: "일주일 남았어요. 아끼지 말고 써주세요!",
        0: "오늘까지예요. 피부를 위해 보내주세요."}

def next_alarm(left):
    """남은 날이 left 일 때 (다음 알림까지 남은 날, 그때 보낼 문장). 더 올 알림이 없으면 None."""
    best = None
    for day in TEXT:
        if day <= left and (best is None or day > best):
            best = day
    if best is None:
        return None
    return (left - best, TEXT[best])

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