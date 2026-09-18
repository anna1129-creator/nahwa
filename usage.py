from datetime import datetime, date
import storage
import os
from dotenv import load_dotenv

load_dotenv()
PRICE_IN = float(os.getenv("PRICE_INPUT_PER_1M_KRW",0))
PRICE_OUT = float(os.getenv("PRICE_OUTPUT_PER_1M_KRW",0))
BUDGET = float(os.getenv("MONTHLY_BUDGET_KRW", 0))
USAGE_PATH = os.path.join(storage.base_dir, "data", "usage.json")
def add_usage(model, input_tokens, output_tokens, result, path=USAGE_PATH):
    usage = {}
    usage["model"]= model
    usage["output_tokens"]= output_tokens 
    usage["input_tokens"]= input_tokens
    usage["result"]=result
    usage["when"]=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    storage.add_item(usage,path)

def load_usage(path=USAGE_PATH):
    return storage.load_all(path)

def total_cost(records):
    cost_i = 0
    cost_o = 0
    for r in records:
        cost_i += r["input_tokens"]
        cost_o += r["output_tokens"]
    cost_i = cost_i / 1000000 * PRICE_IN
    cost_o = cost_o / 1000000 * PRICE_OUT
    return cost_i+cost_o

def today_cost(path=USAGE_PATH):
    today = str(date.today())
    picked = []
    for r in load_usage(path):
        if r["when"].startswith(today):
            picked.append(r)
    return total_cost(picked)


def month_cost(path=USAGE_PATH):
    today = str(date.today())
    month = today[:7]
    picked = []
    for r in load_usage(path):
        if r["when"].startswith(month):
            picked.append(r)
    return total_cost(picked)

def over_budget(path=USAGE_PATH, budget=BUDGET):
    if budget <= 0:
        return False 
    else:
        return month_cost(path) > budget
