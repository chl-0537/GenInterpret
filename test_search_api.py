import random
import json
from utilities import *
from bs4 import BeautifulSoup
import re
from prompt import prompt_policy, prompt_knowledge_retrieval, prompt_solution_generate_en, prompt_query_generate_en, prompt_answer_generate_en, prompt_answer_vote_en, prompt_chunk_summary_en

endpoint = "https://api.bing.microsoft.com/v7.0/search"
bing_api_key = "39220fd2f19e4b4fab03c691b453105f"

google_search_engine = "d54bb6204177546dd"
google_api_key = "AIzaSyAUPt1AOMDxL6op4Jj7luYr0Y50GRthQ50"

query = "扁桃体炎怎么办"

result = call_bing_search(endpoint, bing_api_key, query, 10)
# result = call_google_search(google_search_engine, google_api_key, query, 10)
print(result)


def split_by_chars(text, chunk_size=1000, overlap=200):
    # 存储分割后的文本块
    chunks = []

    # 当前文本块的起始位置
    start = 0

    while start < len(text):
        # 计算当前文本块的结束位置
        end = start + chunk_size

        # 截取文本块并添加到列表中
        chunks.append(text[start:end])

        # 更新下一个文本块的起始位置，考虑重叠部分
        start += chunk_size - overlap

    print(chunks)
    return chunks


def crawl_bing_text(search):

    text_list = []
    try:
        value = search["webPages"]["value"]

        for i in range(len(value)):
            url = value[i]['url'] if 'url' in value[i] else ""
            res = requests.get(url)
            res.encoding = 'utf-8'

            soup = BeautifulSoup(res.text, 'html.parser')
            text = soup.get_text().replace('\n', '').strip()
            text_list.append(text)

    except Exception as e:
        print(e)
        return text_list

    return text_list


def crawl_google_text(search):

    text_list = []
    try:
        value = search["items"]

        for i in range(len(value)):
            url = value[i]['link'] if 'link' in value[i] else ""
            res = requests.get(url)
            res.encoding = 'utf-8'

            soup = BeautifulSoup(res.text, 'html.parser')
            text = soup.get_text().replace('\n', '').strip()
            text_list.append(text)

    except Exception as e:
        print(e)
        return text_list

    return text_list


def text_cut(text_list):
    result_list = []
    for item in text_list:
        print(item)
        result_list = result_list + split_by_chars(item, 1000)
    return result_list


def get_similar_text(result_list):
    similar_text_list = []
    similar_num_list = []
    for item in result_list:
        similarity = cosine_similarity(calculate_ngram_vector(item, 1), calculate_ngram_vector(query, 1))
        similar_num_list.append(similarity)
        similar_text_list.append(item)
        if len(similar_num_list) > 10:
            min_index = similar_num_list.index(min(similar_num_list))
            similar_num_list.pop(min_index)
            similar_text_list.pop(min_index)
    return similar_text_list


def get_text_summary(similar_text_list):
    search_summary_list = []
    for item in similar_text_list:
        demo_prompt = prompt_chunk_summary_en.prompt.strip()
        test_prompt = f"Question: {query}\n\nSearch: {item}\n\nSummary: "
        full_prompt = demo_prompt + "\n\n" + test_prompt
        messages = [
            {"role": "user", "content": full_prompt},
        ]
        search_summary = get_openai_response(messages, "bc709d6234e04a80ab2d744eb2434086")
        if search_summary == "" or search_summary == None:
            search_summary = None
        print(search_summary)
        search_summary_list.append(search_summary)
    return search_summary_list


# text_list = crawl_google_text(result)
text_list = crawl_bing_text(result)
result_list = text_cut(text_list)
similar_text_list = get_similar_text(result_list)
search_summary_list = get_text_summary(similar_text_list)
print(search_summary_list)


