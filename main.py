import date_utils
import storage


while True:
    print("======🌼=======\n1. 화장품 등록\n2. 내 화장대 보기\n3. 종료")
    answer = input("1,2,3 중에 골라주세요:")
    if answer == "1":
        print("등록(준비중)")
    elif answer == "2":
        my_cos = storage.load_all()
        if not my_cos:
            print("아직 등록된 화장품이 없어요.")
        else:
            my_cosmetic = date_utils.expiry_list(my_cos)
            for cos in my_cosmetic:
                if cos["left"] <= 0:
                    print(f"제품명:{cos["name"]} 사용기한:{cos["expiry"]} 기한만료")
                else :
                    print(f"제품명:{cos["name"]} 사용기한:{cos["expiry"]} {cos["left"]}일 남음")

    elif answer == "3":
        print("안녕히 가세요🌼")
        break
    else:
        print("다시 1,2,3 중에 골라주세요")
