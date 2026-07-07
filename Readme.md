##Agent Development Kit 



======  Model: ======= 
Here we use Groq SDK API for model which helps to connect the LLM to our agent.
How we implement  it 
* from myadk import GroqAIModel
* model = GroqAIModel()
It will create the model client for interact with the LLM

====== Tools: ======
Here we convert tool into the JSON Schema because only the JSON Schema can be understand by LLM. It is a wrapper which make the python function as tools 
How we implement it
* from adk import tool
* @tool
It is add as a decorator to python function which we want to use as a tool

====== Executor: ====== 
Here it is responsible for executing the tool which is call by the LLM in JSON Schema format where it extract the tool and execute it.


======= Agent: ========
It is like a storage center where it stores all related information about the agent like model, tools , agent name and instruction how model will behaves.

