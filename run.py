import os
import sys
import json
import argparse
import random
from tqdm import tqdm

# add the parent directory to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utilities import *
from model import Solver


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data_root', type=str, default='./dataset')
    parser.add_argument('--output_root', type=str, default='./results')
    parser.add_argument('--model', type=str, default='LBYL', choices=['cot', 'LBYL'])
    parser.add_argument('--label', type=str, default='LBYL')
    # 修改标志
    parser.add_argument('--task_name', type=str, default='Strategy_gpt4_1104')
    parser.add_argument('--test_split', type=str, default='minitest',
                        choices=['train', 'val', 'test', 'minitrain', 'minival', 'minitest'])
    parser.add_argument('--test_number', type=int, default=30)
    parser.add_argument('--seed', type=int, default=0)
    # module prediction
    parser.add_argument('--modules', nargs='+', default=None, help='default modules')
    parser.add_argument('--policy_engine', type=str, default="gpt-3.5-turbo", help='engine for module prediction')
    parser.add_argument('--policy_temperature', type=float, default=0., help='temperature for module prediction')
    parser.add_argument('--policy_max_tokens', type=int, default=128, help='max tokens for module prediction')
    # knowledge retrieval
    parser.add_argument('--kr_engine', type=str, default="gpt-3.5-turbo", help='engine for knowledge retrieval')
    parser.add_argument('--kr_temperature', type=float, default=0., help='temperature for knowledge retrieval')
    parser.add_argument('--kr_max_tokens', type=int, default=512, help='max tokens for knowledge retrieval')
    # query generator
    parser.add_argument('--qg_engine', type=str, default="gpt-3.5-turbo", help='engine for query generator')
    parser.add_argument('--qg_temperature', type=float, default=0., help='temperature for query generator')
    parser.add_argument('--qg_max_tokens', type=int, default=64, help='max tokens for query generator')
    parser.add_argument('--qg_patience', type=int, default=5, help='patience for query generator')
    # search
    # parser.add_argument('--endpoint', type=str, default='https://api.bing.microsoft.com/v7.0/search')
    parser.add_argument('--search_count', type=int, default=10, help='search number for web search')
    # solution_generator
    parser.add_argument('--sg_engine', type=str, default="gpt-3.5-turbo", help='engine for solution generator')
    parser.add_argument('--sg_temperature', type=float, default=0., help='temperature for solution generator')
    parser.add_argument('--sg_max_tokens', type=int, default=512, help='max tokens for solution generator')
    parser.add_argument('--sg_patience', type=int, default=5, help='patience for solution generator')
    # answer_generator
    parser.add_argument('--ag_engine', type=str, default="gpt-3.5-turbo", help='engine for solution generator')
    parser.add_argument('--ag_temperature', type=float, default=0., help='temperature for solution generator')
    parser.add_argument('--ag_max_tokens', type=int, default=512, help='max tokens for solution generator')
    parser.add_argument('--ag_patience', type=int, default=5, help='patience for solution generator')
    # debug
    parser.add_argument('--debug', action='store_true')
    args = parser.parse_args()

    print('====Input Arguments====')
    print(json.dumps(vars(args), indent=2, sort_keys=False))
    return args


if __name__ == "__main__":

    args = parse_args()

    # Build the solver
    solver = Solver(args)
    print(f"# Number of test examples: {len(solver.examples)}\n")

    # Get the result file
    result_root = f"{args.output_root}/{args.task_name}"
    os.makedirs(result_root, exist_ok=True)
    cache_file = f"{result_root}/{args.label}_{args.test_split}_cache.json"
    cache_jsonl = f"{result_root}/{args.label}_{args.test_split}_cache.jsonl"
    result_file = f"{result_root}/{args.label}_{args.test_split}.json"
    print(result_file)

    count, correct, wrong, sum_f1 = 0, 0, 0, 0
    if os.path.exists(result_file):
        print(f"Result file exists: {result_file}")
        with open(result_file, 'r') as f:
            result = json.load(f)
        count = result['count']
        correct = result['correct']
        wrong = result['wrong']
        sum_f1 = result['sum_f1']
        print(f"Count: {count}, Correct: {correct}, Wrong: {wrong}, Sum_F1: {sum_f1}")
    pids = solver.pids[count:]  # only use the remaining problems
    print(pids)
    pid = 0
    args.debug = True
    run_count = 0

    while pid < len(pids):
        solver.cache = {"pid": pid}  # clear the cache

        if args.debug:
            print("\n\n===================================\n")
            print(f"# [Pid]: {pid}\n")  # problem id

        count += 1  # number of current results
        solver.cache["example"] = solver.examples[pid]  # get one example

        # [0] 对问题预先生成答案
        input, output = solver.pre_generate()
        if args.debug:
            print(f"======== [Module]: Pre_generator ========\n")
            print(f"# [Input]\n{input}\n")
            print(f"# [Output]\n{output}\n")

        # [1] 对问题生成查询语句或关键词
        input, output = solver.query_generator()
        if args.debug:
            print(f"======== [Module]: Query_generator ========\n")
            print(f"# [Input]\n{input}\n")
            print(f"# [Output]\n{output}\n")

        # [2] web search 查找答案
        input, output = solver.web_search()
        if args.debug:
            print(f"======== [Module]: Web_search ========\n")
            print(f"# [Input]\n{input}\n")
            print(f"# [Output]\n{output}\n")

        input, output = solver.search_summary()
        if args.debug:
            print(f"======== [Module]: Search_summary ========\n")
            print(f"# [Input]\n{input}\n")
            print(f"# [Output]\n{output}\n")

        # [3] 整合答案
        input, output = solver.solution_generator()
        if args.debug:
            print(f"======== [Module]: Solution_generator ========\n")
            print(f"# [Input]\n{input}\n")
            print(f"# [Output]\n{output}\n")

        # [4] 答案规范
        input, output = solver.answer_generator()
        if args.debug:
            print(f"======== [Module]: Answer_generator ========\n")
            print(f"# [Input]\n{input}\n")
            print(f"# [Output]\n{output}\n")

        # [5] 专家投票，对比原先答案和后续答案
        input, output = solver.answer_select()
        if args.debug:
            print(f"======== [Module]: Answer_selection ========\n")
            print(f"# [Input]\n{input}\n")
            print(f"# [Output]\n{output}\n")

        # [6] 对答案进行反推，让大模型提供解释链
        input, output = solver.answer_forward()
        if args.debug:
            print(f"======== [Module]: Answer_forward ========\n")
            print(f"# [Input]\n{input}\n")
            print(f"# [Output]\n{output}\n")

        # [7] 与先前的证据链进行对比，若存在幻觉，则对解释链进行修正
        input, output = solver.chain_check()
        if args.debug:
            print(f"======== [Module]: Chain_check ========\n")
            print(f"# [Input]\n{input}\n")
            print(f"# [Output]\n{output}\n")

        # [8] 引导模型重新生成答案
        input, output = solver.final_generate()
        if args.debug:
            print(f"======== [Module]: Final_generate ========\n")
            print(f"# [Input]\n{input}\n")
            print(f"# [Output]\n{output}\n")

        if ("not possible to determine" in solver.cache["prediction"] or
                "cannot be determined" in solver.cache["prediction"] or
                "is not provided" in solver.cache["prediction"] or
                "无法回答" in solver.cache["prediction"]) and (run_count <= 3):
            run_count = run_count + 1
            count = count - 1
            continue

        # 保存结果
        count, correct, wrong, sum_f1 = save_result(cache_file, cache_jsonl, result_file, solver, count, correct, wrong, sum_f1, args)
        # 下一个问题
        pid = pid + 1
        run_count = 0


