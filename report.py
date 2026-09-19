import storage
import os
from datetime import datetime

REPORT_PATH = os.path.join(storage.base_dir, "data", "deleted.json")

def add_record(reason, days_open, pao_month, brand, name, path=REPORT_PATH):
    record = {}
    record["reason"] = reason
    record["days_open"]=days_open
    record["pao_month"]=pao_month
    record["brand"]=brand
    record["name"]=name
    record["when"]=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    storage.add_item(record, path)

def load_record(path=REPORT_PATH):
    return storage.load_all(path)