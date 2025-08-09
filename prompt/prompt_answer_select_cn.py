prompt_LBYL = """
现在给你一个问题、第一个答案和第二个答案。你应该仔细地、循序渐进地检查这些答案，选择你认为更加正确、更加具体的答案。如果你认为第一个答案是正确的，输出 1。如果您认为第二个答案是正确的，请输出 2。如果您认为两个答案相同，请输出 1。


Question: 96年奥运会是在哪里开的

First Answer: 在北京召开。

Second Answer: 1996年亚特兰大奥运会于1996年7月19日在美国亚特兰大开幕，8月4日闭幕。

Output: 2


Question: 1 + 1 = ?

First Answer: 2

Second Answer: 10

Output: 1


Question: 人体中最丰富的元素是什么？ 

First Answer: 人体中氧气含量最高

Second Answer: 氧气

Output: 1


"""