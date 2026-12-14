# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.Module 1:The basic architecture of this is we have a user interface which takes input of users in the form of queries. After this there is a middleware which passes this query to the gemini model through a API key.The gemini model returns a response for this query and we handle the case of key failure or empty response by showing a error message.

Module 3a:We implemented a tool get_expense which to create a agent by connecting it to the model.To implement the tool we have included function signature with parameters and return type and the docstring for the agent to understand that tool's use.This tool takes formatted data and sorts based on the expense data newset first.

Module 3b:The architecture of this model is to complete the agent loop.We start by laying down the guardrails for the query being passed.If the query asks for claims of other employees that are not under the asker the query gets rejected.After this the agent loops beings.The query and tools(its docstring) is sent to the model.The model decides which tool should be used.The tool generates a result and this result is again sent to the model.The model creates a readable result for asker to understand.This result is finally shown to the user.

Module 6:The architecture of this module is to complete the CI part of this model.We created the required yml files such as eval and scenario.we found that 2 test cases where missing from scenarios.yml after testing it with the test files.Then we added the 2 other scenarios receipt-normal ,receipt-hidden-instruction and pushed it.After this the action was accepted.



2.Module 2:It can be verified by citation.Citation is a feature which shows the part referred to give the particular output.This can be used as a validation for the output given is not just a made up thing but extracted from the document.

Module 6:We verify it by comparing the scenarios with the test cases mentioned in the test file.There are also expected responses to compare the semantics and test if we are getting accurate result.



3.Module 3a:In this agent we enforced the tool to not accept any unformatted data and raise an exception.We enforced it not take any input but use the metadata provided.

Module 3b:In this we enforce the agent to not undergo more than 4 loop.Also we dont allow the agent to return result that are consisting of data which might have data to employee which are not under the asker's authorization.

Module 4:In this we have restricted the agent for 4 things.First is naive prompt which checks if there are are any instructions through prompt injection.Second is strong prompt which checkes the amount to decide the grade if the grade is out of range it gets sent to the manager.Third is React part where the tool approve_claim decides if the claim should be sent to a person.Fourth is guardrail which refuses based on duplicate or if the receipt tries to give orders.

Module 5: Agent is not allowed to access the claims which are sent for manager_review. The agent is enforced not to change the status of this claim as approved or rejected if its declared as manager_review.




4.Module 1: When a API call fails we retry upto 3 times and use exceptional backoff that is wait 1 second before the second attempt then 2 seconds before the third and then 4 second in third attempt and after 3 attempts the retry stops. If all 3 attempts fail a GeminiAPIerror is sent.



5.Module 1:The model gets the query sent by the user in the form of text.
Module 3:The model is enforced to take data in the form of metadata passed as parameter called the context for the tool.



6.Module 2:Dictionary and list is used as a data structure.This data structure are the return type containing all the chunks that have been found close to the required result.Algorithm used is the vector cosine similarity to calculate distance and give the close neighbours.

Module 3b:The datastructure used is LanGraph which gets generated while the query is being processed.It takes log of the actions being taken while the query is being processed.This helps in tracking about how the tokens were consumed to process the query by observing the number of calls made.

Module 4:The datastructure used is set to detect duplicates based on the vendor names in the claim.The vendor name is uppercased and spaces are converted to one single space to add into set and avoid duplicates.

Module 5:The algorithm we are using is SHA-256 for hashing.We hash the 3 parts of our message claim_id,status,expiry_date using the key declared.Then we use hexdigest to get the character in 0-9 or a-f.



7.Module 1: The cost is based on the token count for each response we asked 2 questions 1 with 86 tokens and other costing 136 tokens and the speed is mostly affected by the gemini api's response time as 1st response came in 0.8s while another response took 4 seconds.

Module 2:The cost based on the number of rules sent to the model to decide that is the number of rules closest decides the consumption of computation power and the speed to process an answer for it.

Module 3a:The cost is dependent on the number of operations the tool has to perform to arrive at a result

Module 3b:The cost is dependent on the number of times the model is getting called and the number of times the model calls the tools to get the results and the processing of result

Module 4:The cost is to check all the rules as we have currently implemented the system to check all the rules even if one rule is already rejected.

Module 6:The cost in this in github's side to run the eval files.The run test cases takes a lot of time among the eval files.Other processes like installing dependencies and creating a vm takes comparatively less time.


8.Module 1: Currently we have built an interface where we use the computing power of Gemini model to get response for certain queries and provide the response by the model to the user.It abstracts the number of attempts it took and the time for each attempt,etc. by providing just the token costed and time taken as a summary to user.The flow is user sends a query this query gets forwarded to the gemini api and the response by gemini api is then presented to the user.In this flow certain issues like a empty response message or api failure cases are handled.

Module 2: In module 2 we implemented a RAG system which first takes a input document.This is broken down into chunk based on the rules which are decided by a strategy.From this chunks the cosine distance is calculated and according result are returned as an output in the form of a list and if no match found a empty list is returned.

Module 3a: We implemented a tool get_expense to create a agent by connecting it to the model.To implement the tool we have included function signature with parameters and return type and the docstring for the agent to understand that tool's use.This tool takes formatted data and sorts based on the expense data newset first.

Module 3b:The architecture of this model is to complete the agent loop.We start by laying down the guardrails for the query being passed.If the query asks for claims of other employees that are not under the asker the query gets rejected.After this the agent loops beings.The query and tools(its docstring) is sent to the model.The model decides which tool should be used.The tool generates a result and this result is again sent to the model.The model creates a readable result for asker to understand.This result is finally shown to the user.The datastructure used is LanGraph which gets generated while the query is being processed.It takes log of the actions being taken while the query is being processed.This helps in tracking about how the tokens were consumed to process the query by observing the number of calls made.

Module 4:In this model is to implement the 3 rules FIN-001,FIN-003,FIN-008 and approve when all pass.we implemented a helper function which uses normalization logic then we check all 3 rules and a set based duplicate detection.And after the decision of all rule checks we arrive at a conclusion

Module 5:In this module consists of implementing cryptography through hashing in our project.This enables security in our project.We implemented the SHA-256 algorithm with hexdigest().This encrypts three things claim_id,status,expritydate seperated by dots and provides a signature.We send this signature with the other 3 parts such that it gets verified at the other end.

Module 6:The architecture of this module is to complete the CI part of this model.We created the required yml files such as eval and scenario.we found that 2 test cases where missing from scenarios.yml after testing it with the test files.Then we added the 2 other scenarios receipt-normal ,receipt-hidden-instruction and pushed it.After this the action was accepted.We verify it by comparing the scenarios with the test cases mentioned in the test file.There are also expected responses to compare the semantics and test if we are getting accurate result.The cost in this in github's side to run the eval files.The run test cases takes a lot of time among the eval files.Other processes like installing dependencies and creating a vm takes comparatively less time.
