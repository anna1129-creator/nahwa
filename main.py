import date_utils
import storage


while True:
    print("======🌼=======\n1. 화장품 등록\n2. 내 화장대 보기\n3. 종료")
    answer = input("1,2,3 중에 골라주세요:")
    if answer == "1":
        add_cos = {}
        add_cos["brand"]=input("브랜드를 입력하세요:")
        while True:
                add_cos["name"]=input("제품명을 입력하세요:")
                add_cos["name"]=add_cos["name"].strip()
                if add_cos["name"] == "" :
                    print("제품명을 다시 확인해주세요")
                    continue
                break
        while True:
            try:
                add_cos["open"]=input("화장품을 개봉한 날이 언제인가요?\n개봉일 (예: 2026-09-01)")
                date_utils.to_date(add_cos["open"])
            except (ValueError, IndexError):
                print("2026-10-01과 같은 형식으로 입력해주세요.")
                continue
            break
        while True:
            try:
                add_cos["pao_month"]=(int(input("사용기한을 입력하세요:\n개봉 후 사용기한(단위:개월, 예: 12)")))
            except ValueError :
                print("숫자로 입력해주세요.")
                continue
            if add_cos["pao_month"] <= 0:
                print("1 이상으로 입력해주세요.")
                continue
            break
        storage.add_item(add_cos)
        cal_pao = date_utils.to_date(add_cos["open"])
        cal_pao = date_utils.add_month(cal_pao,add_cos["pao_month"])
        print(f"저장되었습니다. 만료일은 {cal_pao}입니다.")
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
