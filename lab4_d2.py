import yaml
from yaml.loader import SafeLoader
import json

with open('schedule.yaml', encoding='utf-8') as f:
    data = yaml.load(f, Loader=SafeLoader)
    print(data)

    json_string = json.dumps(data, indent=2, ensure_ascii=False)
    print(json_string)
