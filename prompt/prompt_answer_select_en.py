prompt_LBYL = """
Given the question, the first answer, and the second answer. You should give careful and step-by-step check. Choose the answer you think is more correct and specific. If you think the first answer is right, output 1. If you think the second answer is right, output 2.  If you think the answers are the same, output 1.


Question: Where were the 1996 Olympic Games held

First Answer: Held in Beijing.

Second Answer: The 1996 Atlanta Olympics opened on July 19, 1996 in Atlanta, USA and closed on August 4.

Output: 2


Question: 1 + 1 = ?

First Answer: 2

Second Answer: 10

Output: 1


Question: What are the most abundant elements in the human body? 

First Answer: Oxygen definitively holds first place

Second Answer: Oxygen

Output: 1


"""