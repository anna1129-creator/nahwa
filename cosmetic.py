from datetime import date,timedelta
import date_utils

class Cosmetic:
    def __init__ (self,brand,name,dating,pao_month):
        self.brand = brand
        self.name = name
        self.dating = dating
        self.pao_month = pao_month
    @property
    def expiry(self):
        open_day = date_utils.to_date(self.dating)
        return date_utils.add_month(open_day, self.pao_month)
    @property
    def left(self):
        return (self.expiry - date.today()).days
    @property
    def is_expired(self):
        return self.left <=0











if __name__ == "__main__":
    c = Cosmetic("나화","토너","2026-09-10",12)
    print(c.name,c.dating)
    print(c.expiry)
    print(c.left)