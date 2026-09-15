import date_utils
import storage


while True:
    print("======🌼=======\n1. 화장품 등록\n2. 내 화장대 보기\n3. 종료")
    answer = input("1,2,3 중에 골라주세요:")
    if answer == "1":
        print("등록(준비중)")
    elif answer == "2":
        print("보기(준비중)")
    elif answer == "3":
        print("안녕히 가세요🌼")
        break
    else:
        print("다시 1,2,3 중에 골라주세요")
