import time
import random

import Levenshtein
import openai
import json
from bs4 import BeautifulSoup
from openai import AzureOpenAI
import func_timeout
import requests
import math
from collections import Counter
import numpy as np
from prompt import prompt_policy, prompt_knowledge_retrieval, prompt_solution_generate_en, prompt_query_generate_en, prompt_answer_generate_en, prompt_answer_vote_en, prompt_chunk_summary_en

from typing import Union, Any
from math import isclose

from googlesearch import search
import pprint


def safe_execute(code_string: str, keys=None):
    def execute(x):
        try:
            exec(x)
            locals_ = locals()
            if keys is None:
                return locals_.get('ans', None)
            else:
                return [locals_.get(k, None) for k in keys]
        except Exception:
            return None

    try:
        ans = func_timeout.func_timeout(1, execute, args=(code_string,))
    except func_timeout.FunctionTimedOut:
        ans = None
    return ans


# 字符串转为向量
def calculate_ngram_vector(string, n):
    # 使用滑动窗口将字符串划分为N个连续的字符片段
    ngrams = [string[i:i + n] for i in range(len(string) - n + 1)]
    # 统计每个片段的出现次数
    ngram_vector = Counter(ngrams)
    return ngram_vector


# 计算余弦相似度
def cosine_similarity(vector1, vector2):
    # 计算向量的内积
    dot_product = sum(vector1[key] * vector2[key] for key in vector1 if key in vector2)
    # 计算向量的模长
    magnitude1 = math.sqrt(sum(vector1[key] ** 2 for key in vector1))
    magnitude2 = math.sqrt(sum(vector2[key] ** 2 for key in vector2))
    # 计算余弦相似度
    similarity = dot_product / (magnitude1 * magnitude2)
    return similarity


def answer_equal(prediction, answer):
    if prediction[0].lower() == answer[0].lower():
        return True
    # elif cosine_similarity(calculate_ngram_vector(prediction, 1), calculate_ngram_vector(answer, 1)) >= 0.8:
    elif Levenshtein.jaro_winkler(prediction, answer) >= 0.8:
        return True
    elif answer.lower() in prediction.lower():
        return True
    elif prediction.lower() in answer.lower():
        return True
    else:
        return False


def gpt_equal(solver, prediction, answer):
    if prediction[0].lower() == answer[0].lower():
        return True
    question_text = solver.get_question_text()
    demo_prompt = f"""
            Given the prediction and the answer, you need to carefully consider whether the prediction and answer express the same meaning. If the same meaning is roughly expressed, please output "YES"; Otherwise, output 'NO'.

            
            Question: 电影《热辣滚烫》导演是谁

            Prediction: 电影《热辣滚烫》的导演是贾玲。

            Answer: 贾玲

            Output: YES
            
            
            Question: What took place first, The Korean War or The Western Allied invasion of Germany?

            Prediction: The Western Allied invasion of Germany

            Answer: The invasion of Germany by the Western Allies occurred first.

            Output: YES
            
            
            Question: where did eleanor roosevelt die?

            Prediction: San Francisco

            Answer: New York City

            Output: NO
            """

    # test prompt
    if "options" in solver.cache["example"]:
        options = solver.cache["example"]["options"]
        test_prompt = f"Question: {question_text}\n\nOptions: {options}\n\nPrediction: {prediction}\n\nAnswer: {answer}\n\nOutput: "
    else:
        test_prompt = f"Question: {question_text}\n\nPrediction: {prediction}\n\nAnswer: {answer}\n\nOutput: "
    # full prompt
    full_prompt = demo_prompt + "\n\n" + test_prompt
    messages = [
        {"role": "user", "content": full_prompt},
    ]

    # execute the module
    # query = get_chat_response(messages, self.api_key, self.qg_engine, self.qg_temperature, self.qg_max_tokens)
    answer = get_openai_response(messages, solver.api_key, solver.qg_engine, solver.qg_temperature, solver.qg_max_tokens)
    if answer == "" or answer == None:
        answer = None
    if answer == "YES":
        return True
    else:
        return False


def text_equal(prediction, answer):
    similarity = cosine_similarity(calculate_ngram_vector(prediction, 1), calculate_ngram_vector(answer, 1))
    if similarity >= 0.8:
        return True
    else:
        return False


def qa_f1_score(prediction, answer):
    prediction_tokens = prediction.split()
    ground_truth_tokens = answer.split()
    common = Counter(prediction_tokens) & Counter(ground_truth_tokens)
    num_same = sum(common.values())
    if num_same == 0:
        return 0
    precision = 1.0 * num_same / len(prediction_tokens)
    recall = 1.0 * num_same / len(ground_truth_tokens)
    f1 = (2 * precision * recall) / (precision + recall)
    return f1


def get_codex_response(prompt, api_key, engine="code-davinci-002", temperature=0, max_tokens=256, top_p=1, n=1,
                       patience=10, sleep_time=0):
    while patience > 0:
        patience -= 1
        try:
            response = openai.Completion.create(engine=engine,
                                                prompt=prompt,
                                                api_key=api_key,
                                                temperature=temperature,
                                                max_tokens=max_tokens,
                                                top_p=top_p,
                                                n=n,
                                                stop=['\n\n'],
                                                frequency_penalty=0,
                                                presence_penalty=0)
            prediction = response["choices"][0]["text"].strip()
            if prediction != "" and prediction != None:
                return prediction
        except Exception as e:
            print(e)
            if sleep_time > 0:
                time.sleep(sleep_time)
    return ""


def get_gpt3_response(prompt, api_key, engine="text-davinci-002", temperature=0, max_tokens=256, top_p=1, n=1,
                      patience=100, sleep_time=0):
    while patience > 0:
        patience -= 1
        try:
            response = openai.Completion.create(engine=engine,
                                                prompt=prompt,
                                                api_key=api_key,
                                                temperature=temperature,
                                                max_tokens=max_tokens,
                                                top_p=top_p,
                                                n=n,
                                                stop=['\n\n'],
                                                frequency_penalty=0,
                                                presence_penalty=0)
            prediction = response["choices"][0]["text"].strip()
            if prediction != "" and prediction != None:
                return prediction
        except Exception as e:
            print(e)
            if sleep_time > 0:
                time.sleep(sleep_time)
    return ""


def get_chat_response(messages, api_key, model="gpt-3.5-turbo", temperature=0, max_tokens=256, n=1, patience=100,
                      sleep_time=0):
    while patience > 0:
        patience -= 1
        try:
            response = openai.ChatCompletion.create(model=model,
                                                    messages=messages,
                                                    api_key=api_key,
                                                    temperature=temperature,
                                                    max_tokens=max_tokens,
                                                    n=n)
            if n == 1:
                prediction = response['choices'][0]['message']['content'].strip()
                if prediction != "" and prediction != None:
                    return prediction
            else:
                prediction = [choice['message']['content'].strip() for choice in response['choices']]
                if prediction[0] != "" and prediction[0] != None:
                    return prediction

        except Exception as e:
            print(e)
            if sleep_time > 0:
                time.sleep(sleep_time)
    return ""


def get_openai_response(messages, api_key, model="", temperature=0, max_tokens=1024, n=1, patience=500, sleep_time=30):

    while patience > 0:
        patience -= 1
        try:
            client = AzureOpenAI(
                # This is the default and can be omitted
                api_key=api_key,
                api_version="2023-05-15",
                azure_endpoint="https://lechuang-gpt4.openai.azure.com/",
                azure_deployment="lechuang-gpt-4-turbo-bak"
            )

            # client = AzureOpenAI(
            #     # This is the default and can be omitted
            #     api_key=api_key,
            #     api_version="2023-05-15",
            #     azure_endpoint="https://lechuang.openai.azure.com",
            #     azure_deployment="lechuang-gpt-35-bak"
            # )

            response = client.chat.completions.create(model=model,
                                                      messages=messages,
                                                      temperature=temperature,
                                                      max_tokens=max_tokens,
                                                      n=n)

            if n == 1:
                prediction = response.choices[0].message.content
                if prediction != "" and prediction is not None:
                    return prediction.strip()

        except Exception as e:
            print(e)
            if sleep_time > 0:
                time.sleep(sleep_time)
    return ""


def floatify_ans(ans):
    if ans is None:
        return None
    elif type(ans) == dict:
        ans = list(ans.values())[0]
    elif type(ans) == bool:
        ans = ans
    elif type(ans) in [list, tuple]:
        if not ans:
            return None
        else:
            try:
                ans = float(ans[0])
            except Exception:
                ans = str(ans[0])
    else:
        try:
            ans = float(ans)
        except Exception:
            ans = str(ans)
    return ans


def score_string_similarity(str1, str2):
    if str1 == str2:
        return 2.0
    elif " " in str1 or " " in str2:
        str1_split = str1.split(" ")
        str2_split = str2.split(" ")
        overlap = list(set(str1_split) & set(str2_split))
        return len(overlap) / max(len(str1_split), len(str2_split))
    else:
        return 0.0


def normalize_prediction_tabmwp(prediction, options=None, unit=None):
    # the numerical answer
    if isinstance(prediction, float):
        prediction = round(prediction, 3)
        return prediction

    # the string answer
    if isinstance(prediction, str):
        prediction = prediction.replace('$', '')
        if unit:
            prediction = prediction.replace(unit, '')
        prediction = prediction.strip().lower()

        if not options:
            # numeric answer: convert to float
            try:
                if '/' in prediction:
                    prediction = int(prediction.split('/')[0]) / int(prediction.split('/')[1])
                elif ',' in prediction:
                    prediction = float(prediction.replace(',', ''))
                elif '%' in prediction:
                    prediction = float(prediction.split('%')[0]) / 100
                else:
                    prediction = float(prediction)
            except Exception:
                pass

                # the string answer from choices
    if options:
        options = [x.lower() for x in options]
        if prediction is None:
            prediction = options[0]
        elif isinstance(prediction, str):
            if prediction not in options:
                # find the most similar option
                scores = [score_string_similarity(x, prediction) for x in options]
                max_idx = int(np.argmax(scores))  # json does not recognize NumPy data types
                prediction = options[max_idx]
    return prediction


def normalize_ground_tabmwp(gt_ans, ans_type=None):
    if ans_type in ['integer_number', 'decimal_number']:
        if '/' in gt_ans:
            gt_ans = int(gt_ans.split('/')[0]) / int(gt_ans.split('/')[1])
        elif ',' in gt_ans:
            gt_ans = float(gt_ans.replace(',', ''))
        elif '%' in gt_ans:
            gt_ans = float(gt_ans.split('%')[0]) / 100
        else:
            gt_ans = float(gt_ans)
    elif ans_type.endswith('_text'):
        gt_ans = str(gt_ans)
    else:
        raise ValueError(ans_type)
    return gt_ans


def normalize_ground_scienceqa(gt_ans):
    gt_ans = gt_ans.lower()
    return gt_ans


def normalize_prediction_scienceqa(prediction, options=None):
    # the string answer from choices
    if options:
        options = [x.lower() for x in options]
        if prediction is None:
            prediction = options[0]
        elif isinstance(prediction, str):
            if prediction not in options:
                # find the most similar option
                scores = [score_string_similarity(x, prediction) for x in options]
                max_idx = int(np.argmax(scores))  # json does not recognize NumPy data types
                prediction = options[max_idx]
    return prediction


def get_precision(gt_ans: float) -> int:
    precision = 5
    if '.' in str(gt_ans):
        precision = len(str(gt_ans).split('.')[-1])
    return precision


def safe_equal(prediction: Union[bool, float, str],
               reference: Union[float, str],
               include_percentage: bool = False,
               is_close: float = False) -> bool:
    if prediction is None:
        return False
    elif type(prediction) == bool:
        # bool questions
        if prediction:
            return reference == 'yes'
        else:
            return reference == 'no'
    elif type(reference) == str and type(prediction) == str:
        # string questions
        prediction = prediction.strip().lower()
        reference = reference.strip().lower()
        return prediction == reference
    else:
        # number questions
        if include_percentage:
            gt_result = [reference / 100, reference, reference * 100]
        else:
            gt_result = [reference]
        for item in gt_result:
            try:
                if is_close:
                    if isclose(item, prediction, rel_tol=0.001):
                        return True
                precision = min(get_precision(prediction), get_precision(item))
                if round(prediction, precision) == round(item, precision):
                    return True
            except Exception:
                continue
        return False


def call_bing_search(endpoint, bing_api_key, query, count):
    headers = {'Ocp-Apim-Subscription-Key': bing_api_key}
    params = {"q": query, "textDecorations": True,
              "textFormat": "HTML", "count": count, "mkt": "en-GB"}
    try:
        # server = _validate_server(endpoint)  # server address
        server_response = requests.get(endpoint, headers=headers, params=params)
        resp_status = server_response.status_code
        if resp_status == 200:
            result = server_response.json()
            return result
    except:
        pass

    return None


def call_google_search(google_search_engine, google_api_key, query, count):
    get_url = f"https://www.googleapis.com/customsearch/v1?key={google_api_key}&q={query}&cx={google_search_engine}&start={0}&num={count}"
    ret = requests.get(get_url)
    return ret.json()



def parse_bing_result(result):
    responses = []
    try:
        value = result["webPages"]["value"]
    except:
        return responses

    for i in range(len(value)):
        snippet = value[i]['snippet'] if 'snippet' in value[i] else ""
        snippet = snippet.replace("<b>", "").replace("</b>", "").strip()
        if snippet != "":
            responses.append(snippet)

    return responses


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


def is_contains_chinese(strs):
    for _char in strs:
        if '\u4e00' <= _char <= '\u9fa5':
            return True
    return False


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

    return chunks


def text_cut(text_list, context=""):
    result_list = []
    if context != "":
        context = json.dumps(context, ensure_ascii=False).replace('[', '').replace(']', '')
        result_list = split_by_chars(context, 1000)
    for item in text_list:
        result_list = result_list + split_by_chars(item, 1000)
    return result_list


def get_similar_text(query, result_list):
    similar_text_list = []
    similar_num_list = []
    for item in result_list:
        similarity = Levenshtein.jaro_winkler(item, query)
        similar_num_list.append(similarity)
        similar_text_list.append(item)
        if len(similar_num_list) > 10:
            min_index = similar_num_list.index(min(similar_num_list))
            similar_num_list.pop(min_index)
            similar_text_list.pop(min_index)
    return similar_text_list


def get_text_summary(query, similar_text_list):
    search_summary_list = []
    for item in similar_text_list:
        demo_prompt = prompt_chunk_summary_en.prompt.strip()
        test_prompt = f"Question: {query}\n\nSearch: {item}\n\nSummary: "
        full_prompt = demo_prompt + "\n\n" + test_prompt
        messages = [
            {"role": "user", "content": full_prompt},
        ]
        search_summary = get_openai_response(messages, "3367dada076a42d292dbc6dcd48c74ba")
        if (search_summary == "" or search_summary == None or "is not mentioned" in search_summary
                or "is no relevant" in search_summary or "is no information" in search_summary
                or "does not provide" in search_summary or "do not provide" in search_summary
                or "do not contain" in search_summary or "no specific information" in search_summary):
            continue
        print(search_summary)
        search_summary_list.append(search_summary)
    return search_summary_list


def save_result(cache_file, cache_jsonl, result_file, solver, count, correct, wrong, sum_f1, args):
    # [4] Evaluate the results
    # normalize the number in the text
    answer = solver.cache["example"]["a"]
    # if "options" in solver.cache["example"]:
    #     options = solver.cache["example"]["options"]
    #     answer = options[answer]
    prediction = solver.cache["prediction"]

    # if safe_equal(prediction, answer):
    # if text_equal(prediction, answer):
    if answer_equal(prediction, answer):
        correct += 1
        true_false = True
    else:
        wrong += 1
        true_false = False

    f1 = qa_f1_score(prediction, answer)
    sum_f1 += f1

    solver.cache["prediction"] = prediction
    solver.cache["true_false"] = true_false

    print(f"# [Answer]\n{answer}\n")
    print(f"# [Prediction]\n{prediction}\n")
    print(f"# [true_false]\n{true_false}\n")

    acc = correct / count * 100
    avg_f1 = sum_f1 / count

    # [5] Save the results
    with open(cache_file, "a", errors='ignore') as f:
        try:
            f.write(json.dumps(solver.cache, indent=2, separators=(',', ': '), ensure_ascii=False) + "\n")
        except Exception as e:
            print(e)
            print(solver.cache)

    with open(cache_jsonl, "a", errors='ignore') as f:
        try:
            json.dump(solver.cache, f)
            f.write('\n')
        except Exception as e:
            print(e)
            print(solver.cache)

    # save the result
    result = {'acc': acc, 'correct': correct, 'wrong': wrong, 'count': count, 'sum_f1': sum_f1, 'avg_f1': avg_f1,
              'args': vars(args)}
    with open(result_file, 'w', encoding="UTF-8") as f:
        json.dump(result, f, indent=2, separators=(',', ': '), ensure_ascii=False)

    return count, correct, wrong, sum_f1

