#
prompt = """
You are an answer summary master, provide you with some searched materials. You need to carefully consider the questions, check if there is any content related to the quesiton, summarize the final answer and your explanation from these answers.


Question: Which writer was from England, Henry Roth or Robert Erskine Childers?

Search: ['Robert Erskine Childers was a writer and Irish nationalist.', 'Robert Erskine Childers was a writer and Irish nationalist.', 'Robert Erskine Childers was a writer and Irish nationalist.', 'Robert Erskine Childers was a writer and Irish nationalist.', 'Robert Erskine Childers was a writer and Irish nationalist.', 'Robert Erskine Childers was a writer and Irish nationalist. He was born in England but raised in Wicklow, Ireland. He worked in the British diplomatic service and was a first-class sailor. Childers made powerful enemies in the pro-Treaty side and became a ferocious opponent of the Anglo-Irish Treaty.', 'Robert Erskine Childers was a writer and Irish nationalist.', 'Robert Erskine Childers was a writer and Irish nationalist.', 'Robert Erskine Childers was a writer and Irish nationalist.', 'There is no relevant information in the search result that can answer the question.']

Summary: Robert Erskine Childers was a writer and Irish nationalist


Question: In French history, through which coup did the legendary figure Napoleon seize power?

Search: ['Napoleon seized power through the Coup of 18 Brumaire', 'Napoleon seized power through a coup', 'Napoleon seized power through a coup', 'Napoleon seized power through a coup, but the specific coup is not mentioned.', 'Napoleon seized power through a military coup', 'Napoleon seized power through a coup.', 'Napoleon seized power through a coup.', 'Napoleon seized power through the coup of 1796.', 'Napoleon was exiled to Saint Helena after being defeated by the Sixth Coalition.', 'No relevant material specifies which coup Napoleon used to seize power.']

Summary: Napoleon seized power through the Coup of 18 Brumaire.


Question: What are the most abundant elements in the human body? 

Search: ['The most common elements in the human body are not mentioned in the search result.', 'Oxygen is the most abundant element in the human body, making up 65% to 67% of its weight.', 'The most abundant elements in the human body are oxygen, carbon, and hydrogen. Oxygen holds first place, making up 65% to 67% of the human body. Carbon comes in at second place, comprising around 18% to 19% of the body by weight. Hydrogen, although it has the most number of atoms in the body, only makes up 9% to 10% of our bodies by mass.', 'The most abundant elements in the human body are oxygen, carbon, hydrogen, nitrogen, and calcium. Oxygen holds first place, making up 65% to 67% of the human body. Carbon, hydrogen, and nitrogen are also abundant and play important roles in various biological processes. Calcium, although not as abundant as the other elements, is still present in the body and is primarily found in the bones and teeth.', 'The most abundant elements in the human body are oxygen, carbon, hydrogen, and nitrogen.', 'The search result does not contain any relevant information that can answer the question.', 'The search results do not contain any relevant information to answer the question about the most abundant elements in the human body.', 'The search result does not contain any relevant information to answer the question.', 'The search result is not acceptable.']

Summary: Oxygen is the most abundant element in the human body, making up 65% to 67% of its weight.


Question: What political document did France adopt in 1789?

Search: ['The French Revolution (the French bourgeois revolution from 1789 to 1794)', 'France adopted a political document in 1789.', 'France adopted the Declaration of the Rights of Man and of the Citizen in 1789.', 'France adopted the Declaration of the Rights of Man and of the Citizen in 1789.', 'France adopted the Declaration of the Rights of Man and of the Citizen in 1789.', 'The search result does not provide any information about the political book passed in France in 1789.', 'There is no relevant information in the search result that answers the question.', 'France adopted the Declaration of the Rights of Man and of the Citizen in 1789.', 'France adopted the Declaration of the Rights of Man and of the Citizen in 1789.', 'There is no relevant information in the search result that answers the question.']

Summary: In 1789, France adopted a political document, the Declaration of the Rights of Man and of the Citizen.


Please read the following question and answers, and generate the summary step by step.
"""