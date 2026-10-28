from datetime import date,timedelta
from cosmetics import date_utils

class Cosmetic:

    TILT_DAYS = 14
    WILT_DAYS = 7
    FALLEN_DAYS = 0

    def __init__ (self,brand,name,dating,pao_month,id=None):
        self.brand = brand
        self.name = name
        self.dating = dating
        self.pao_month = pao_month
        self.id = id
    @property
    def pao_expiry(self):
        open_day = date_utils.to_date(self.dating)
        return date_utils.add_month(open_day, self.pao_month)
    @property
    def use_by(self):
        return self.pao_expiry
    @property
    def left(self):
        return (self.use_by - date.today()).days
    @property
    def is_expired(self):
        return self.left <=0
    @property
    def flower(self):
        if self.left > self.TILT_DAYS:
            return "bloom"
        elif self.left > self.WILT_DAYS:
            return "tilt"
        elif self.left > self.FALLEN_DAYS:
            return "wilt"
        else:
            return "fallen"

    def to_dict(self):
        d = {}
        d["brand"] = self.brand
        d["name"] = self.name
        d["open_date"] = self.dating
        d["pao_month"] = self.pao_month
        d["id"] = self.id
        return d

    def __repr__(self):
        return f"Cosmetic({self.brand},{self.name},{self.dating},{self.pao_month},{self.id})"
def from_dict(d):
    return Cosmetic(d["brand"],d["name"],d["open_date"],d["pao_month"],d.get("id"))


if __name__ == "__main__":
    c = Cosmetic("나화","토너","2026-09-10",12)
    print(c.name,c.dating)
    print(c.expiry)
    print(c.left)
    d = c.to_dict()
    print(from_dict(d).to_dict() == d)  