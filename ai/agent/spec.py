"""Gemini 에게 알려 주는 도구 설명서. 이름은 ai/tools.py 의 함수 이름과 같다"""
from google.genai import types

from cosmetics.category import CATEGORIES
from cosmetics.ingredients import ROLES

SMALL_CATEGORIES = [small for smalls in CATEGORIES.values() for small in smalls]
REASONS = ["used_up", "expired", "not_suitable", "mistake"]
FIELDS = ["brand", "name", "open_date", "pao_month", "category"]

READ_TOOLS = {"my_cosmetic_list", "my_deleted_summary", "search_cos", "cosmetic_ingredients", "find_by_ingredient", "my_suspect_ingredients"}
WRITE_TOOLS = {"insert_cos", "delete_cos", "update_cos"}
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
        name="search_cos",
        description=(
            "Find the user's cosmetics by conditions, most urgent first. Use it instead of my_cosmetic_list when the user "
            "asks about a brand, part of a product name, a kind of product, or what ends within some days. "
            "Every condition is optional; send only what the user said. Returns count and items like my_cosmetic_list."
        ),
        parameters=S(
            type="OBJECT",
            properties={
                "brand": S(type="STRING", description="Part of the brand name"),
                "name": S(type="STRING", description="Part of the product name"),
                "category": S(type="STRING", enum=SMALL_CATEGORIES, description="Kind of product"),
                "max_days_left": S(type="INTEGER", description="Only items whose days_left is this or less (already past ones included)"),
            },
        ),
    ),
    types.FunctionDeclaration(
        name="cosmetic_ingredients",
        description=(
            "The saved full ingredient list (전성분) of one cosmetic on the user's shelf, in label order. "
            "saved is false when the user has not saved it yet. Get cos_id from my_cosmetic_list or search_cos first."
        ),
        parameters=S(type="OBJECT", properties={"cos_id": S(type="INTEGER", description="id from my_cosmetic_list or search_cos")},
                     required=["cos_id"]),
    ),
    types.FunctionDeclaration(
        name="find_by_ingredient",
        description=(
            "Find the user's current cosmetics whose saved ingredient list contains this ingredient (part of the name is fine, "
            "e.g. '향료', '알코올', '나이아신'), or any ingredient with this role (e.g. role '보습' for '보습 성분 든 거'). "
            "Send ingredient, role, or both. roles maps matched ingredients to their role, an AI classification for reference. "
            "Also returns without_ingredient_list (cosmetics with no saved list) and, with role, not_classified_yet, "
            "so the answer may be incomplete."
        ),
        parameters=S(type="OBJECT", properties={
            "ingredient": S(type="STRING", description="Ingredient name or part of it, as the user said"),
            "role": S(type="STRING", enum=ROLES, description="What the ingredient mainly does in cosmetics"),
        }),
    ),
    types.FunctionDeclaration(
        name="my_suspect_ingredients",
        description=(
            "Ingredients that appeared more often in products the user removed as not_suitable than in products they used up. "
            "Only products with a saved ingredient list count, and only ingredients found in 2 or more not_suitable products. "
            "This is an overlap in the user's records, not a diagnosis or a cause."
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
        name="update_cos",
        description=(
            "Fix one field of one cosmetic on the user's shelf. Get cos_id from my_cosmetic_list or search_cos first. "
            "field: brand, name, open_date (send YYYY-MM-DD), pao_month (months, like 12), category (one of the app's kinds). "
            "The last usable day is recalculated. This only shows a confirm card to the user; nothing changes until the user presses confirm."
        ),
        parameters=S(
            type="OBJECT",
            properties={
                "cos_id": S(type="INTEGER", description="id from my_cosmetic_list or search_cos"),
                "field": S(type="STRING", enum=FIELDS),
                "value": S(type="STRING", description="New value as text, like '2026-11-01' or '12'"),
            },
            required=["cos_id", "field", "value"],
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
