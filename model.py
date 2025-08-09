import os
import re
import sys
import json
import openai
import random

from utilities import *
from prompt import (
    prompt_solution_generate_en, prompt_query_generate_en, prompt_answer_generate_en,
    prompt_answer_vote_en, prompt_search_summary_en, prompt_pre_generate_en,
    prompt_answer_select_en, prompt_answer_forward_en, prompt_chain_check_en,
    prompt_final_generate_en,
    prompt_solution_generate_cn, prompt_query_generate_cn, prompt_answer_generate_cn,
    prompt_search_summary_cn, prompt_pre_generate_cn,
    prompt_answer_select_cn, prompt_answer_forward_cn, prompt_chain_check_cn,
    prompt_final_generate_cn, prompt_final_generate_en_judge, prompt_pre_generate_en_judge
)

# OpenAI
openai.api_key = os.getenv("OPENAI_API_KEY")
# openai.api_key = "bc709d6234e04a80ab2d744eb2434086"
openai.api_key = "3367dada076a42d292dbc6dcd48c74ba"
print(openai.api_key)

# bing
bing_api_key = os.getenv("BING_API_KEY")
bing_api_key = "39220fd2f19e4b4fab03c691b453105f"
print(bing_api_key)
# b03ec4f7c0e1463eb824afad65677c08 39220fd2f19e4b4fab03c691b453105f

# google
google_search_engine = "d54bb6204177546dd"
google_api_key = "AIzaSyAUPt1AOMDxL6op4Jj7luYr0Y50GRthQ50"
print(google_search_engine)
print(google_api_key)

# time
time_string = time.strftime('%Y-%m-%d', time.localtime())


class Solver:

    def __init__(self, args):
        # arguments
        for key, value in vars(args).items():
            setattr(self, key, value)

        # external arguments
        self.api_key = openai.api_key
        self.examples, self.pids = self.load_data()     # 一次性加载所有数据

    def load_data(self):
        # 加载数据，pid_splits是切分数据及之后的id分组，按照不同的需要获取不一样的id，从而获得不一样的数据
        # load test data
        _examples = json.load(open(os.path.join(self.data_root, "Strategy/dev.json"), encoding='utf-8'))
        pids = list(range(0, len(_examples)))

        random.shuffle(_examples)

        examples = {pid: _examples[pid] for pid in pids}

        # limit the number of test examples
        if self.test_number > 0:
            if self.test_number < len(pids):
                pids = pids[:self.test_number]
                examples = {key: value for key, value in examples.items() if key in pids}

        return examples, pids

    def get_question_text(self):
        if "question_text" in self.cache:
            return self.cache["question_text"]

        # context
        text_context = self.cache["example"]["q"]
        context = " ".join([text_context]).strip()

        # question text
        question = self.cache["example"]["q"]

        # option
        if "options" in self.cache["example"]:
            choices = self.cache["example"]["options"]
            option = " ".join(choices)
            if context != "":
                question_text = f"{question}\n\nContext: {context}\n\nOptions: {option}"
            else:
                question_text = f"{question}\n\nOptions: {option}"
            self.cache["question_text"] = question_text
        else:
            question_text = self.cache["example"]["q"]
            self.cache["question_text"] = question_text

        return question_text

    def get_metadata(self):
        if "metadata" in self.cache:
            return self.cache["metadata"]

            # extract metadata
        metadata = {}
        example = self.cache["example"]
        metadata["q"] = example["q"]

        self.cache["metadata"] = metadata
        return metadata

    def answer_directly(self):
        # get the example
        question_text = self.get_question_text()
        metadata = self.get_metadata()
        response = self.cache["response"] if "response" in self.cache else ""

        # demo prompt
        # demo_prompt = f"""
        # Today is {time_string}. Given the question (and the context), you should give a answer. You should give consice and step-by-step solutions. Finally, give a answer for the question.
        #
        #
        # Question: ____不是古典主义戏剧的代表人物。
        #
        # Options: A. 高乃依 B. 拉辛 C. 莎士比 D. 莫里哀
        #
        # Answer: C. 莎士比
        # """
        demo_prompt = f"""
                Today is {time_string}. Given the question , you should give a answer. You should give consice and step-by-step solutions. Finally, give a answer for the question. You can only answer "true" or "false".


                Question: Is it wise to feed a Snickers bar to a poodle?

                Options: Snickers bars are not suitable for dogs and can be harmful to their health. It is not wise to feed a Snickers bar to a poodle.

                Answer: false
                """
        # test prompt
        if "options" in self.cache["example"]:
            options = self.cache["example"]["options"]
            if response != "":
                test_prompt = f"Question: {question_text}\n\nOptions: {options}\n\nMetadata: {metadata}\n\n{response}\n\nAnswer: "
            else:
                test_prompt = f"Question: {question_text}\n\nOptions: {options}\n\nMetadata: {metadata}\n\nAnswer: "
        else:
            if response != "":
                test_prompt = f"Question: {question_text}\n\nMetadata: {metadata}\n\n{response}\n\nAnswer: "
            else:
                test_prompt = f"Question: {question_text}\n\nMetadata: {metadata}\n\nAnswer: "
        # full prompt
        full_prompt = demo_prompt + "\n\n" + test_prompt
        messages = [
            {"role": "user", "content": full_prompt},
        ]

        # execute the module
        # query = get_chat_response(messages, self.api_key, self.qg_engine, self.qg_temperature, self.qg_max_tokens)
        answer = get_openai_response(messages, self.api_key, self.qg_engine, self.qg_temperature, self.qg_max_tokens)
        if answer == "" or answer == None:
            answer = None

        # update the cache
        self.cache["direct_answer"] = answer
        self.cache["answer_directly:input"] = test_prompt
        self.cache["answer_directly:output"] = answer
        return test_prompt, answer

    def pre_generate(self):
        # get the example
        question_text = self.get_question_text()
        metadata = self.get_metadata()
        response = self.cache["response"] if "response" in self.cache else ""

        # demo prompt
        if is_contains_chinese(question_text):
            demo_prompt = f"今天是{time_string}" + prompt_pre_generate_cn.prompt.strip()
        else:
            # demo_prompt = f"Today is {time_string}" + prompt_pre_generate_en.prompt.strip()
            demo_prompt = f"Today is {time_string}" + prompt_pre_generate_en_judge.prompt.strip()
        # test prompt
        if "options" in self.cache["example"]:
            options = self.cache["example"]["options"]
            if response != "":
                test_prompt = f"Question: {question_text}\n\nOptions: {options}\n\n{response}\n\nAnswer: "
            else:
                test_prompt = f"Question: {question_text}\n\nOptions: {options}\n\nAnswer: "
        else:
            if response != "":
                test_prompt = f"Question: {question_text}\n\n{response}\n\nAnswer: "
            else:
                test_prompt = f"Question: {question_text}\n\nAnswer: "
        # full prompt
        full_prompt = demo_prompt + "\n\n" + test_prompt
        messages = [
            {"role": "user", "content": full_prompt},
        ]

        # execute the module
        # query = get_chat_response(messages, self.api_key, self.qg_engine, self.qg_temperature, self.qg_max_tokens)
        answer = get_openai_response(messages, self.api_key, self.qg_engine, self.qg_temperature, self.qg_max_tokens)
        if answer == "" or answer == None:
            answer = None

        # update the cache
        self.cache["query"] = answer
        self.cache["pre_generate:input"] = test_prompt
        self.cache["pre_generate:output"] = answer
        return test_prompt, answer

    def query_generator(self):
        # get the example
        question_text = self.get_question_text()
        # question_text = self.
        metadata = self.get_metadata()
        response = self.cache["response"] if "response" in self.cache else ""

        # demo prompt
        if is_contains_chinese(question_text):
            demo_prompt = f"今天是{time_string}" + prompt_query_generate_cn.prompt.strip()
        else:
            demo_prompt = f"Today is {time_string}" + prompt_query_generate_en.prompt.strip()
        # demo_prompt = prompt_qg.prompt_keyword.strip()
        # test prompt
        if "options" in self.cache["example"]:
            options = self.cache["example"]["options"]
            if response != "":
                test_prompt = f"Question: {question_text}\n\nOptions: {options}\n\n{response}\n\nQuery: "
            else:
                test_prompt = f"Question: {question_text}\n\nOptions: {options}\n\nQuery: "
        else:
            if response != "":
                test_prompt = f"Question: {question_text}\n\n{response}\n\nQuery: "
            else:
                test_prompt = f"Question: {question_text}\n\nQuery: "
        # full prompt
        full_prompt = demo_prompt + "\n\n" + test_prompt
        messages = [
            {"role": "user", "content": full_prompt},
        ]

        # execute the module
        # query = get_chat_response(messages, self.api_key, self.qg_engine, self.qg_temperature, self.qg_max_tokens)
        query = get_openai_response(messages, self.api_key, self.qg_engine, self.qg_temperature, self.qg_max_tokens)
        if query == "" or query == None:
            query = None

        # update the cache
        self.cache["query"] = query
        self.cache["query_generator:input"] = test_prompt
        self.cache["query_generator:output"] = query
        return test_prompt, query

    def web_search(self):
        # get the module input
        endpoint = "https://api.bing.microsoft.com/v7.0/search"
        count = self.search_count
        query = self.cache["query"] if "query" in self.cache else None
        response = self.cache["response"] if "response" in self.cache else ""

        if query == "no":
            # update the cache
            self.cache["response"] = self.cache["query"]
            self.cache["bing_search:input"] = self.cache["query"]
            self.cache["bing_search:output"] = self.cache["query"]
            return self.cache["bing_search:input"], self.cache["bing_search:output"]

        # excute the module (call the Bing Search API and get the responses)
        if query != None and query != "":
            result = call_bing_search(endpoint, bing_api_key, query, count)
            # result = call_google_search(google_search_engine, google_api_key, query, count)
        else:
            result = None

        # 检索之后爬取整个网页，分块，相似度取top_k，top_k文档总结
        self.cache["text_list"] = crawl_bing_text(result)
        # self.cache["text_list"] = crawl_google_text(result)
        if "context" in self.cache["example"]:
            result_list = text_cut(self.cache["text_list"], self.cache["example"]["context"])
        else:
            result_list = text_cut(self.cache["text_list"])
        similar_text_list = get_similar_text(query, result_list)
        responses = get_text_summary(query, similar_text_list)

        if len(responses) > 0 and responses[0] != "":
            response += f"\n\nBing search response: {responses}"

        # update the cache
        self.cache["response"] = response
        self.cache["bing_search:input"] = query
        self.cache["bing_search:output"] = responses
        return query, responses

    def search_summary(self):
        question_text = self.get_question_text()
        search_text = self.cache["bing_search:output"]
        # demo_prompt = prompt_ss.prompt.strip()
        if is_contains_chinese(question_text):
            demo_prompt = f"今天是{time_string}" + prompt_search_summary_cn.prompt.strip()
        else:
            demo_prompt = f"Today is {time_string}" + prompt_search_summary_en.prompt.strip()
        test_prompt = f"Question: {question_text}\n\nSearch: {search_text}\n\nSummary: "
        full_prompt = demo_prompt + "\n\n" + test_prompt
        messages = [
            {"role": "user", "content": full_prompt},
        ]
        search_summary = get_openai_response(messages, self.api_key, self.qg_engine, self.qg_temperature, self.qg_max_tokens)
        if search_summary == "" or search_summary == None:
            search_summary = None

        # update the cache
        self.cache["search_summary"] = search_summary
        self.cache["search_summary:input"] = test_prompt
        self.cache["search_summary:output"] = search_summary
        return test_prompt, search_summary

    def build_prompt_for_sg_LBYL(self):
        # get the input
        question_text = self.get_question_text()
        metadata = self.get_metadata()
        # response = self.cache["response"] if "response" in self.cache else ""
        search_summary = self.cache["search_summary"] if "search_summary" in self.cache else ""

        # build the prompt
        if is_contains_chinese(question_text):
            demo_prompt = f"今天是{time_string}" + prompt_solution_generate_cn.prompt_LBYL.strip()
        else:
            demo_prompt = f"Today is {time_string}" + prompt_solution_generate_en.prompt_LBYL.strip()

        if "options" in self.cache["example"]:
            options = self.cache["example"]["options"]
            if search_summary != "":
                test_prompt = f"Question: {question_text}\n\nOptions: {options}\n\nSearch summary: {search_summary}\n\nSolution: "
            else:
                test_prompt = f"Question: {question_text}\n\nOptions: {options}\n\nSolution: "
        else:
            if search_summary != "":
                test_prompt = f"Question: {question_text}\n\nSearch summary: {search_summary}\n\nSolution: "
            else:
                test_prompt = f"Question: {question_text}\n\nSolution: "

        full_prompt = demo_prompt + "\n\n" + test_prompt  # full prompt
        return test_prompt, full_prompt

    def build_prompt_for_av_LBYL(self):
        # get the input
        question_text = self.get_question_text()
        answer = self.cache["solution_generator:output"]
        response = self.cache["response"] if "response" in self.cache else ""

        # build the prompt
        if is_contains_chinese(question_text):
            demo_prompt = f"Today is {time_string}" + prompt_answer_vote_en.prompt_LBYL.strip()
        else:
            demo_prompt = f"Today is {time_string}" + prompt_answer_vote_en.prompt_LBYL.strip()

        test_prompt = f"Question: {question_text}\n\nAnswer: {answer}\n\n{response}\n\nOutput: "

        full_prompt = demo_prompt + "\n\n" + test_prompt  # full prompt
        return test_prompt, full_prompt

    def build_prompt_for_ag_LYBL(self):
        # get the input
        question_text = self.get_question_text()
        metadata = self.get_metadata()
        context = self.cache["solution_generator:output"]
        response = self.cache["response"] if "response" in self.cache else ""

        # build the prompt
        if is_contains_chinese(question_text):
            demo_prompt = f"今天是{time_string}" + prompt_answer_generate_cn.prompt_LBYL.strip()
        else:
            demo_prompt = f"Today is {time_string}" + prompt_answer_generate_en.prompt_LBYL.strip()

        if response != "":
            test_prompt = f"Question: {question_text}\n\nContext: {context}\n\nMetadata: {metadata}\n\n{response}\n\nAnswer: "
        else:
            test_prompt = f"Question: {question_text}\n\nContext: {context}\n\nMetadata: {metadata}\n\nAnswer: "
        full_prompt = demo_prompt + "\n\n" + test_prompt  # full prompt
        return test_prompt, full_prompt

    def build_prompt_for_as_LYBL(self):
        # get the input
        question_text = self.get_question_text()
        first_answer = self.cache["pre_generate:output"]
        second_answer = self.cache["prediction"]
        response = self.cache["response"] if "response" in self.cache else ""

        # build the prompt
        if is_contains_chinese(question_text):
            demo_prompt = f"今天是{time_string}" + prompt_answer_select_cn.prompt_LBYL.strip()
        else:
            demo_prompt = f"Today is {time_string}" + prompt_answer_select_en.prompt_LBYL.strip()

        if response != "":
            test_prompt = f"Question: {question_text}\n\n{response}\n\nFirst Answer: {first_answer}\n\nSecond Answer: {second_answer}\n\nOutput: "
        else:
            test_prompt = f"Question: {question_text}\n\nFirst Answer: {first_answer}\n\nSecond Answer: {second_answer}\n\nOutput: "
        full_prompt = demo_prompt + "\n\n" + test_prompt  # full prompt
        return test_prompt, full_prompt

    def build_prompt_for_af_LYBL(self):
        # get the input
        question_text = self.get_question_text()
        answer = self.cache["prediction"]

        # build the prompt
        if is_contains_chinese(question_text):
            demo_prompt = f"今天是{time_string}" + prompt_answer_forward_cn.prompt_LBYL.strip()
        else:
            demo_prompt = f"Today is {time_string}" + prompt_answer_forward_en.prompt_LBYL.strip()

        if "options" in self.cache["example"]:
            options = self.cache["example"]["options"]
            test_prompt = f"Question: {question_text}\n\nOptions: {options}\n\nAnswer: {answer}\n\nExplanation: "
        else:
            test_prompt = f"Question: {question_text}\n\nAnswer: {answer}\n\nExplanation: "
        full_prompt = demo_prompt + "\n\n" + test_prompt  # full prompt
        return test_prompt, full_prompt

    def build_prompt_for_cc_LYBL(self):
        # get the input
        question_text = self.get_question_text()
        materials = self.cache["search_summary"] if "search_summary" in self.cache else ""
        explanation = self.cache["explanation"]

        # build the prompt
        if is_contains_chinese(question_text):
            demo_prompt = f"今天是{time_string}" + prompt_chain_check_cn.prompt_LBYL.strip()
        else:
            demo_prompt = f"Today is {time_string}" + prompt_chain_check_en.prompt_LBYL.strip()

        if "options" in self.cache["example"]:
            options = self.cache["example"]["options"]
            test_prompt = f"Question: {question_text}\n\nOptions: {options}\n\nRetrieve materials: {materials}\n\nExplanation: {explanation}\n\nFinal explanation: "
        else:
            test_prompt = f"Question: {question_text}\n\nRetrieve materials: {materials}\n\nExplanation: {explanation}\n\nFinal explanation: "
        full_prompt = demo_prompt + "\n\n" + test_prompt  # full prompt
        return test_prompt, full_prompt

    def build_prompt_for_fg_LYBL(self):
        # get the input
        question_text = self.get_question_text()
        explanation = self.cache["final_explanation"]

        # build the prompt
        if is_contains_chinese(question_text):
            demo_prompt = f"今天是{time_string}" + prompt_final_generate_cn.prompt_LBYL.strip()
        else:
            # demo_prompt = f"Today is {time_string}" + prompt_final_generate_en.prompt_LBYL.strip()
            demo_prompt = f"Today is {time_string}" + prompt_final_generate_en_judge.prompt_LBYL.strip()

        if "options" in self.cache["example"]:
            options = self.cache["example"]["options"]
            test_prompt = f"Question: {question_text}\n\nOptions: {options}\n\nExplanation: {explanation}\n\nAnswer: "
        else:
            test_prompt = f"Question: {question_text}\n\nExplanation: {explanation}\n\nAnswer: "
        full_prompt = demo_prompt + "\n\n" + test_prompt  # full prompt
        return test_prompt, full_prompt

    def solution_generator(self):
        # get the module input
        test_prompt, full_prompt = self.build_prompt_for_sg_LBYL()

        messages = [
            {"role": "user", "content": full_prompt},
        ]

        # excute the module
        success = False
        patience = self.sg_patience
        count = 0
        while count < patience and not success:
            if self.sg_temperature < 0.1 and count > 0:
                _temperature = min(self.sg_temperature + 0.1, 1.0)
            else:
                _temperature = self.sg_temperature

            # solution = get_chat_response(messages, self.api_key, self.sg_engine, _temperature, self.sg_max_tokens)
            solution = get_openai_response(messages, self.api_key, self.sg_engine, _temperature, self.sg_max_tokens)
            # print(f"Solution: {solution}")

            if "options" in self.cache["example"]:
                pattern = re.compile(r"[Tt]he answer is ([A-Z])")  # "The answer is XXXXX.",
                res = pattern.findall(solution)
                if len(res) > 0:
                    success = True
            else:
                pattern1 = re.compile(r"[Tt]he answer is ")
                res1 = pattern1.findall(solution)
                if len(res1) > 0:
                    success = True
                pattern2 = re.compile(r"答案是")
                res2 = pattern2.findall(solution)
                if len(res2) > 0:
                    success = True
                pattern3 = re.compile(r"答案为")
                res3 = pattern3.findall(solution)
                if len(res3) > 0:
                    success = True
            count += 1

        # update the cache
        self.cache["solution"] = solution
        self.cache["solution_generator:input"] = test_prompt
        self.cache["solution_generator:output"] = solution
        return test_prompt, solution

    def answer_vote(self):
        answer_vote_count = 0
        # get the module input
        if self.model == "LBYL":
            test_prompt, full_prompt = self.build_prompt_for_av_LBYL()

        messages = [
            {"role": "user", "content": full_prompt},
        ]

        answer_vote = get_openai_response(messages, self.api_key, self.sg_engine, 0, self.sg_max_tokens)

        # update the cache
        self.cache["answer_vote"] = answer_vote
        print(answer_vote)
        self.cache["answer_vote:input"] = test_prompt
        self.cache["answer_vote:output"] = answer_vote
        answer_vote_count = answer_vote_count + 1
        while answer_vote.lower() == "no":
            self.solution_generator()
            # get the module input
            if self.model == "LBYL":
                test_prompt, full_prompt = self.build_prompt_for_av_LBYL()

            messages = [
                {"role": "user", "content": full_prompt},
            ]

            answer_vote = get_openai_response(messages, self.api_key, self.sg_engine, 0, self.sg_max_tokens)

            # update the cache
            self.cache["answer_vote"] = answer_vote
            self.cache["answer_vote:input"] = test_prompt
            self.cache["answer_vote:output"] = answer_vote
            answer_vote_count = answer_vote_count + 1
            if answer_vote_count == 5:
                break
        self.cache["answer_vote_count"] = answer_vote_count
        self.cache["answer_vote:input"] = test_prompt
        self.cache["answer_vote:output"] = answer_vote_count
        return test_prompt, answer_vote_count

    def answer_generator(self):
        # get the module input
        output = self.cache["solution"]
        if "options" in self.cache["example"]:
            options = self.cache["example"]["options"]
            inds = ["A", "B", "C", "D"]
            # excute the module
            success = False
            if output:
                if re.match(r'^[a-zA-Z\s]+$', output):
                    pattern = re.compile(r"[Tt]he answer is ([A-Z])")  # "The answer is A.",
                else:
                    pattern = re.compile(r"答案是([A-Z])")  # "答案是A.",
                res = pattern.findall(output)
                if len(res) > 0:
                    ans = res[0]  # "A"
                    if ans in inds[:len(options)]:
                        success = True
                        prediction = options[inds.index(ans)]
            if not success:
                test_prompt, full_prompt = self.build_prompt_for_ag_LYBL()
                messages = [
                    {"role": "user", "content": full_prompt},
                ]
                prediction = get_openai_response(messages, self.api_key, self.ag_engine, self.ag_temperature,
                                                 self.ag_max_tokens)
        else:
            test_prompt, full_prompt = self.build_prompt_for_ag_LYBL()
            messages = [
                {"role": "user", "content": full_prompt},
            ]
            prediction = get_openai_response(messages, self.api_key, self.ag_engine, self.ag_temperature, self.ag_max_tokens)
        # update the cache
        self.cache["prediction"] = prediction
        self.cache["answer_generator:input"] = output
        self.cache["answer_generator:output"] = prediction
        return output, prediction

    def answer_select(self):
        # get the module input
        test_prompt, full_prompt = self.build_prompt_for_as_LYBL()

        messages = [
            {"role": "user", "content": full_prompt},
        ]
        # solution = get_chat_response(messages, self.api_key, self.sg_engine, _temperature, self.sg_max_tokens)
        solution = get_openai_response(messages, self.api_key)
        # print(f"Solution: {solution}")

        prediction = ''

        if solution == '2':
            prediction = self.cache["prediction"]
        else:
            prediction = self.cache["pre_generate:output"]
        if "无法回答" in prediction or "cannot be" in prediction:
            prediction = self.cache["prediction"]

        # update the cache
        self.cache["prediction"] = prediction
        self.cache["answer_select:input"] = test_prompt
        self.cache["answer_select:output"] = prediction
        return test_prompt, prediction

    def answer_forward(self):
        # get the module input
        test_prompt, full_prompt = self.build_prompt_for_af_LYBL()

        messages = [
            {"role": "user", "content": full_prompt},
        ]
        # solution = get_chat_response(messages, self.api_key, self.sg_engine, _temperature, self.sg_max_tokens)
        explanation = get_openai_response(messages, self.api_key)
        # print(f"Solution: {solution}")

        # update the cache
        self.cache["explanation"] = explanation
        self.cache["answer_forward:input"] = test_prompt
        self.cache["answer_forward:output"] = explanation
        return test_prompt, explanation

    def chain_check(self):
        # get the module input
        test_prompt, full_prompt = self.build_prompt_for_cc_LYBL()

        messages = [
            {"role": "user", "content": full_prompt},
        ]
        # solution = get_chat_response(messages, self.api_key, self.sg_engine, _temperature, self.sg_max_tokens)
        final_explanation = get_openai_response(messages, self.api_key)
        # print(f"Solution: {solution}")

        # update the cache
        self.cache["final_explanation"] = final_explanation
        self.cache["chain_check:input"] = test_prompt
        self.cache["chain_check:output"] = final_explanation
        return test_prompt, final_explanation

    def final_generate(self):
        # get the module input
        test_prompt, full_prompt = self.build_prompt_for_fg_LYBL()

        messages = [
            {"role": "user", "content": full_prompt},
        ]
        # solution = get_chat_response(messages, self.api_key, self.sg_engine, _temperature, self.sg_max_tokens)
        prediction = get_openai_response(messages, self.api_key)
        # print(f"Solution: {solution}")

        # update the cache
        self.cache["prediction"] = prediction
        self.cache["final_generate:input"] = test_prompt
        self.cache["final_generate:output"] = prediction
        return test_prompt, prediction



