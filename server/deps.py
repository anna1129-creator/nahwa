"""주소 함수들이 같이 쓰는 것: 로그인한 사람 번호, 세션, 오류 모양"""
from typing import Annotated

from fastapi import Depends, Request
from fastapi.responses import JSONResponse
from pydantic import BeforeValidator


async def _user_id(request: Request) -> int:
    return request.session["user_id"]


async def _session(request: Request) -> dict:
    return request.session


Uid = Annotated[int, Depends(_user_id)]          # 로그인 검사(guard.py)를 지난 뒤라 늘 있다
Session = Annotated[dict, Depends(_session)]


def _number_or_minus(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return -1


Spot = Annotated[int, BeforeValidator(_number_or_minus)]   # 칸 번호. 숫자가 아니면 -1 (없는 칸이라 아무 일도 안 일어난다)


def error(message, status=400):
    """화면이 읽는 오류 모양 {"error": "..."}"""
    return JSONResponse({"error": message}, status_code=status)
