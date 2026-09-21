import date_utils
import storage
from datetime import date, timedelta
from cosmetic import from_dict
import vision
import usage
import report

def ask_reason():
    while True:
        choice = input("왜 버리시나요?\n1.다 썼어요\n2.기한이 지났어요\n3.안 맞아요\n4.잘못 등록했어요\n 0.대답 안 함")
        if choice == "0":
            return "no_answer"
        if choice == "1":
            return "used_up"
        if choice == "2":
            return "expired"
        if choice == "3":
            return "not_suitable"
        if choice == "4":
            return "mistake"
        else :
            print("0~4 중에 골라주세요.")
def ask_open():
    while True:
        choice =input("개봉일을 골라주세요\n1.오늘 2.일주일 전 3.한 달 전 4.두 달 전 5.직접 입력 0.취소")
        if choice == "0":
            return "CANCEL"
        if choice == "5":
            try:
                opened =input("화장품을 개봉일을 적어주세요\n개봉일 (예: 2026-09-01)")
                date_utils.to_date(opened)
                print(f"개봉일은 {opened}입니다.")
                return opened
            except (ValueError, IndexError):
                print("2026-10-01과 같은 형식으로 입력해주세요.")
                continue
        elif choice == "1":
            opened = str(date_utils.day_ago(0))
            print(f"개봉일: {opened}")
            return opened 
        elif choice == "2":
            opened = str(date_utils.day_ago(7))
            print(f"개봉일: {opened}")
            return opened
        elif choice == "3":
            opened = str(date_utils.day_ago(30))
            print(f"개봉일: {opened}")
            return opened
        elif choice == "4":
            opened = str(date_utils.day_ago(60))
            print(f"개봉일: {opened}")
            return opened
        else:
            print("1~5 중에 골라주세요.")
def ask_pao():
    while True:
        raw = input("사용기한(개월, 예:12) 0.취소 b.뒤로 :")
        if raw == "0":
            return "CANCEL"
        if raw == "b":
            return "BACK"
        try:
            pao_m = int(raw)
        except ValueError :
            print("숫자로 입력해주세요:")
            continue
        if pao_m <= 0:
            print("1 이상으로 입력해주세요.")
            continue
        return pao_m
def ask_name():
     while True:
        naming = input("제품명을 입력하세요 0.취소 b.뒤로:")
        naming = naming.strip()
        if naming == "0":
            return "CANCEL"
        if naming == "b":
            return "BACK"
        if naming == "" :
            print("제품명을 다시 확인해주세요")
            continue
        return naming
def ask_brand():
    brand = input("브랜드를 입력하세요 0.취소 b.뒤로")
    if brand == "0":
        return "CANCEL"
    if brand == "b":
        return "BACK"
    return brand
            
while True:
    print("=============\n1.화장품 등록\n2.내 화장대 보기\n3.화장품 버리기\n4.종료")
    answer = input("1,2,3,4 중에 골라주세요:")
    if answer == "1":
        add_cos = {}
        answer2 = input ("사진으로 등록하시겠습니까?(y/n)")
        if answer2 == "y":
            if usage.over_budget():
                print("이번 달 사진 인식 예산을 다 썼어요. 직접 입력으로 등록합니다.")
                add_cos = {"brand": None, "name": None, "pao_month": None}
            else:
                photo_path = input("사진 경로:")
                try:
                    with open(photo_path, "rb") as f:
                        add_cos = vision.read_photo(f.read())
                except Exception as e:
                    print("사진 인식에 실패했어요:", e)
                    yn = input("직접 입력할까요?(y/n)")
                    if yn != "y":
                        continue
                    else:
                        add_cos = {"brand": None, "name": None, "pao_month": None}
        elif answer2 == "n":
            add_cos = {"brand": None, "name": None, "pao_month": None}
        else:
            continue
        steps = []
        if add_cos["brand"] is None:
            steps.append("brand")
        if add_cos["name"] is None:
            steps.append("name")
        if add_cos["pao_month"] is None:
            steps.append("pao_month")
        steps.append("open")
        i = 0
        cancel = False
        while i <len(steps):
            key = steps[i]
            if key == "brand":
                ans = ask_brand()
            elif key == "name":
                ans = ask_name()
            elif key == "pao_month":
                ans = ask_pao()
            else:
                ans = ask_open()
            if ans == "CANCEL":
                cancel = True
                break
            if ans == "BACK":
                if i > 0:
                    i = i - 1
                continue
            add_cos[key] = ans
            i = i+1
        if cancel:
            continue
        storage.add_item(add_cos)
        cal_pao = date_utils.to_date(add_cos["open"])
        cal_pao = date_utils.add_month(cal_pao,add_cos["pao_month"])
        print(f"저장되었습니다. 만료일은 {cal_pao}입니다.")
    elif answer == "2":
        my_cos = storage.load_all()
        if not my_cos:
            print("아직 등록된 화장품이 없어요.")
        else:
            objs = []
            for d in my_cos:                         
                objs.append(from_dict(d))
            my_cosmetic = sorted(objs, key=lambda x: x.left)
            for cos in my_cosmetic:
                if cos.is_expired:
                    print(f"제품명:{cos.name} 사용기한:{cos.expiry} 기한만료")
                else :
                    print(f"제품명:{cos.name} 사용기한:{cos.expiry} {cos.left}일 남음")
    elif answer == "3":
        while True:
            del_cos = storage.load_all()
            if not del_cos:
                print("삭제할 화장품이 없어요")
                break
            else:
                for num,cos  in enumerate(del_cos,1):
                    print(f"{num}.{cos["name"]}")
                try:
                    del_num=int(input("삭제할 화장품 번호를 입력하세요:"))
                    if del_num > len(del_cos) or del_num <= 0:
                        print(f"1~{len(del_cos)} 중에 골라주세요")
                    else:
                        del_cosmetic = del_cos[del_num - 1]
                        yn = input(f"{del_cosmetic["name"]}을 삭제할까요?(y/n)")
                        if yn == "y":
                            reason = ask_reason()
                            report.add_record(reason,
                                              date_utils.days_open(del_cosmetic["open"]),
                                                                   del_cosmetic["pao_month"],
                                                                   del_cosmetic["brand"],
                                                                   del_cosmetic["name"])
                            del_cos.pop(del_num -1)
                            storage.save_all(del_cos)
                            print(f"{del_cosmetic["name"]}(이)가 삭제 되었습니다.")
                            break
                        else:
                            print("메뉴로 돌아갑니다.")
                            break
                except ValueError:
                    print("숫자를 입력하세요.")
    elif answer == "4":
        print("안녕히 가세요")
        break
    else:
        print("다시 1,2,3,4 중에 골라주세요")
