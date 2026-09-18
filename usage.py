from datetime import datetime
import storage
import os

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