> [!NOTE]
> I was part of another project which is getting over at the end of this week. The initial timeline before the release of qualification task, the 2 projects were not clashing. As the qualification task was clashing with the final week, I was not able to give a lot of time to the task. I tried to do as much as I could and made sure I submit only the information I was confident in. I worked on the first part of the task finding the maximum common subgraph but couldnt finish the detailed review and explaination of the output netowrk. I hope you still consider my submission and judge the quality of work rather than the quantity as I wasnt able to dedicate more than a few hours :| 
## Day 1
### Prompt:
Can you please help me get a deeper understanding for the task and link me some papers / articles of websites to help me understand the task. I dont have enough experience in biology to know what these lists are. Lets start first by giving me links to understand what the task wants
### Links:
- https://github.com/sjcabs/fly_connectome_data_tutorial
- https://codex.flywire.ai/faq
- https://www.nature.com/immersive/d42859-024-00053-4/index.html
### Understanding in own words:
We have some graph-esque connections of neurons of fruitflies. These datasets are of different species and gender of flies and of different regions/body parts.  
BANC and FAFB are brain  
MNCS is central nervous system so brain + nerve cord  
MAOL optic lobe

Finding the similar isomorphic graphs is like finding some blueprint which repeats acorss individuals.

## Day 2
### Prompt:
You have 2 huge directed graphs containing nodes and edges in the order of millions. What algorithm would you use to to find an isomorphic subgraph amongst the two.
### Links:
https://en.wikipedia.org/wiki/Maximum_common_induced_subgraph\
### Understanding in own words
Using reduction of maximum independent set we can prove that that maximum common induced subgraph is a NP hard problem. Which means that unless P=NP we dont have an approximation algorithm to solve this problem.  
One possible solution is to build a product graph and find the largest clique in this product graph.  
Another possible solution is the Mc-Split which is a forward checking algorithm. This algorithm outperforms the clique algorithm for several graph types.
## Prompt 2:
Help me understand McSplit algorithm like I am 10. Also is there a way to extend the McSplit algorithm to more than 2 algorithms.
### Links:
https://www.leohe.cn/blog/mcsplit-maximum-common-subgraph-algorithm
https://www.mdpi.com/2079-3197/11/4/69

## Day 3
### Prompt:
I have attached a paper on Multi-Maximum Common Subgraph Problem. I want you to explain the methodology of the algorithm in great detal from the perspective of a person who is about to implement it.
### Copilot-CLI prompt
- In the @explaination.md I have the explaination of a multi-maximum Common Subgraph problem. I want you implement the algorithm for 3 graphs. In the @data/ folder I have 5 csvs each descibing an unweighted directed graph having 2 columns (from and to). I want you make the algorithm to check the Common Subgraph for all 5C3 (10) possibilities of 3 grpahs using the implemented algorithm.  
- The algorithm you have implemented compares the node-id numbers. The problem is such that we need to find isomorophic graphs so the nodes might not have the same id as long as the directed connections are the same we should consider it. Please ensure the graphs are considered unweighted and node-ids are not considered

## Day 4
### Prompt
As per my understanding the maximum common subgraph is an NP hard problem there exist no polynomial timme algorithm to get the exact solution. In my problem there are 1 lakh+ nodes. I read some of the Quasi-MCS strategies in the paper. Whcih ones of the quasi-strategies in your opinion gives the best result. Explain them in details from an implementation perspective. 

### Understanding in my own words:
- 1-iteration Wesfeiler-Lehman hashing  -> groups nodes into structural equivalence domains rather than full graph-degrees
-  Multi-McSplit Backtracking -> Branch through mapping candidates (v1, v2, v3) simultaneously across 3 graphs and then split domains recursively based on directed connectivity (As mentioned in algorithm 1 of the paper)

### Prompt copilot cli
- I have added a file called quasi-strategies.md This contains the explaination of 2 methods Wesfeiler-Lehman hashing and Multi-Split backtracking. I want you to analyse the python codefiles in the codebase and edit the required files to implement these 2 quasiMCS strategies and run the code on the csv files present in the @data/ folder.
- The output format for the output is a csv file containing:  
Three columns, corresponding to the selected datasets.  
N rows, corresponding to matched neurons across datasets.  
Each row should contain the neuron identifiers that participate in the identified correspondence.
- The output looks good, after the timeout the best performing trio was  ('BANC.csv', 'FAFB.csv', 'MCNS.csv'). Can you make a script run_banc_fafb_mcns where you run this trio for a longer timeout duration lets say around 7 hours (25200 seconds timeout).

## Day 4
### Prompt (Continuation is day-1 chat window)
I have understood and implemented the mc-split algorithm on multi-graph to find the largest common shared circuit. I found a graph of 17881 nodes between BANC, FAFB, and MNCS. Now my next task is to utilize the metadata available in Codex (cell types, neurotransmitters, annotations, literature references, etc.) to investigate its biological significance in one of the chosen datasets. I need you to help me with the following specifically:  
First help me decide which one of the 3 datasets (BANC, FAFB, MNCS) has the best biological significance to analyse the common subgraph in.
Then help me with the:  
Visualization of the identified circuit as a network graph  
Visualization of the constituent neurons using Codex 3D meshes.  
Observations, interpretation or biological hypothesis regarding the circuit.  
Relevant literature and citations.
### Understanding in my own words:
FAFB has the deepest annotations, has full programmatic download access through Codex, the most associated literature and hence using FAFB is the better choice.
First step is we need to enrich the circuit with FAFB meta-data.