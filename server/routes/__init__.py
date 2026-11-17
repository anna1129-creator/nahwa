"""자료 주소 묶음. 새 파일을 만들면 ROUTERS 에 넣는다"""
from server.routes import (
    account, admin, alarm, chat, cosmetics, fortune, garden, home, ingredients, login, photo, privacy, push, quiz, room, story, village,
)

ROUTERS = [
    login.router, push.router, account.router, admin.router, privacy.router,
    home.router, cosmetics.router, ingredients.router, photo.router, chat.router, alarm.router, fortune.router,
    garden.router, village.router, room.router, story.router, quiz.router,
]
