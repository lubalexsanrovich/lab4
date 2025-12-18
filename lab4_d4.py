import yaml
from yaml.loader import SafeLoader
import json
import time

def test_yaml_to_json():
    total_time = 0
    for _ in range(100):
        start = time.time()
        with open('schedule.yaml', encoding='utf-8') as f:
            data = yaml.load(f, Loader=SafeLoader)
            json_string = json.dumps(data, indent=4, ensure_ascii=False)
        end = time.time()
        total_time += (end - start)
    return total_time


with open('schedule.yaml', encoding='utf-8') as f:
    print(test_yaml_to_json())
