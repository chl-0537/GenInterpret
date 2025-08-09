#
prompt = """
You are a master of abstract extraction for articles. Please carefully read the original articles crawled from the webpage, which may contain many irrelevant content. You need to combine the content of the question and extract any text that may answer the question from the article.


Question: Which writer was from England, Henry Roth or Robert Erskine Childers?

Search: Robert Erskine Childers was a writer and Irish nationalist, executed for his actions in support of the republican cause in the civil war that followed the establishment of the Irish Free State. Childers, a first cousin of the English politician Hugh Childers, was a clerk in the House of Commons

Summary: Robert Erskine Childers was a writer and Irish nationalist



Question: Where were the 1996 Olympic Games held

Search: The 1996 Atlanta Olympics was an international comprehensive sports event hosted by the International Olympic Committee. It opened on July 19, 1996 in Atlanta, USA and closed on August 4, 1996. The 1996 Atlanta Olympics had a total of 197 participating countries and regions, with 10318 athletes. The competition included 26 major events, 41 sub events, and 271 individual events. 53 countries and regions have won gold medals in the competition, with the United States ranking first with 44 gold medals; In addition, the event created or broke 24 world records. [4-5] Chinese name The 1996 Atlanta Olympics Foreign name Olympic Games Atlanta 1996. Date of event From July 19, 1996 to August 4, 1996 Venue of the event Atlanta, United States Event type Comprehensive category Host organization international olympic committee

Summary: The 996 Atlanta Olympics opened on July 19, 1996 in Atlanta, USA and closed on August 4.



Question: What are the most abundant elements in the human body? 

Search: Those four elements are oxygen, carbon, hydrogen and nitrogen. So what, exactly, do these elements do? Oxygen definitively holds first place, making up 65% to 67% of the human body by...

Summary: Oxygen definitively holds first place



Please read the following question and search result, and generate the summary step by step.
"""