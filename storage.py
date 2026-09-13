import json
import os


def load_all(path="data/cosmetics.json"):
    try:
        with open(path, "r", encoding="utf_8") as f:
            reads = json.load(f)
    except FileNotFoundError:
        reads = []
    return reads


def save_all(items, path="data/cosmetics.json"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf_8") as f:
        json.dump(items, f, ensure_ascii=False)


def add_item(item, path="data/cosmetics.json"):
    reads = load_all(path)
    reads.append(item)
    save_all(reads, path)
