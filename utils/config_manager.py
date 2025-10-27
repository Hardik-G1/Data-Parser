
import json

def load_configs():
    try:
        with open("configs/configs.json", "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_configs(configs):
    with open("configs/configs.json", "w") as f:
        json.dump(configs, f, indent=4)

def add_config(config):
    configs = load_configs()
    configs.append(config)
    save_configs(configs)

def get_config(pdf_type):
    configs = load_configs()
    for c in configs:
        if c["pdf_type_name"] == pdf_type:
            return c
    return None
