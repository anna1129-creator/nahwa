"""Gemini 에게 알려 주는 도구 설명서. 이름은 ai/tools.py 의 함수 이름과 같다"""
from google.genai import types

from cosmetics.category import CATEGORIES

SMALL_CATEGORIES = [small for smalls in CATEGORIES.values() for small in smalls]
REASONS = ["used_up", "expired", "not_suitable", "mistake"]

READ_TOOLS = {"my_cosmetic_list", "my_deleted_summary"}
WRITE_TOOLS = {"insert_cos", "delete_cos"}
NAV_TOOLS = {"open_screen"}

SCREENS = {
    "garden": ("/garden", "나화몬 정원"),
    "list": ("/list", "내 화장대"),
    "photo": ("/photo", "사진으로 등록"),
    "alarm": ("/alarm", "알림"),
    "fortune": ("/fortune", "포춘쿠키"),
    "room": ("/room", "나화몬 방"),
    "story": ("/story", "나화 이야기"),
    "quiz": ("/quiz", "심리테스트"),
}

S = types.Schema

DECLARATIONS = [
    types.FunctionDeclaration(
        name="my_cosmetic_list",
        description=(
            "List the user's opened cosmetics, most urgent first. Each item has id, brand, name, category, "
            "pao_expiry (last day it is safe to use, YYYY-MM-DD) and days_left (0 = today is the last day, negative = already past)."
        ),
    ),
    types.FunctionDeclaration(
        name="my_deleted_summary",
        description=(
            "Summary of cosmetics the user removed: total (mistakes excluded), mistakes, "
            "by_reason counts for used_up / expired / not_suitable, and by_category counts."
        ),
    ),
    types.FunctionDeclaration(
        name="insert_cos",
        description=(
            "Register one opened cosmetic. Send open_date or days_ago (today = 0). "
            "If the period after opening is unknown, leave pao_month out and send category so the app can guess it. "
            "This only shows a confirm card to the user; nothing is saved until the user presses confirm."
        ),
        parameters=S(
            type="OBJECT",
            properties={
                "brand": S(type="STRING", description="Brand exactly as the user wrote it"),
                "name": S(type="STRING", description="Product name without the brand"),
                "category": S(type="STRING", enum=SMALL_CATEGORIES, description="Kind of product"),
                "pao_month": S(type="INTEGER", description="Months it can be used after opening, like 12 for 12M"),
                "open_date": S(type="STRING", description="Opening day as YYYY-MM-DD"),
                "days_ago": S(type="INTEGER", description="How many days ago it was opened"),
            },
            required=["brand", "name"],
        ),
    ),
    types.FunctionDeclaration(
        name="delete_cos",
        description=(
            "Remove one cosmetic from the user's shelf. Get cos_id from my_cosmetic_list first. "
            "reason: used_up (finished it), expired (period is over), not_suitable (did not suit the skin), mistake (registered by mistake). "
            "This only shows a confirm card to the user; nothing is removed until the user presses confirm."
        ),
        parameters=S(
            type="OBJECT",
            properties={
                "cos_id": S(type="INTEGER", description="id from my_cosmetic_list"),
                "reason": S(type="STRING", enum=REASONS),
            },
            required=["cos_id", "reason"],
        ),
    ),
    types.FunctionDeclaration(
        name="open_screen",
        description=(
            "Show the user a button that opens another screen of the app. Use it when the user wants to play or go somewhere: "
            "garden (나화몬 정원, the flower garden and village game), list (my vanity), photo (register by photo), alarm (notifications), "
            "fortune (fortune cookie), room (나화몬's room), story (comics), quiz (personality tests)."
        ),
        parameters=S(
            type="OBJECT",
            properties={"screen": S(type="STRING", enum=list(SCREENS))},
            required=["screen"],
        ),
    ),
]

TOOL = types.Tool(function_declarations=DECLARATIONS)
