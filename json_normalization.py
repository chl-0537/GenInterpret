import os
import json
import re


file_name = "./results/test_Web_0604/LBYL_chatgpt_minitest_cache.json"
file = open(file_name, encoding='utf-8')
with open(file_name, 'r') as file:
    data = json.load(file)

output_name = "./results/test_Web_0604/LBYL_chatgpt_minitest_cache_1.json"
with open(output_name, 'w', encoding='utf-8') as file:
    json.dump(data, file, ensure_ascii=False, indent=4)
