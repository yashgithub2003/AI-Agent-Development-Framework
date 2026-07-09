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




========= SESSION STATE =========== INMEMORYSTATE

from myadk import Agent,Runner,GroqAIModel
from myadk.session import SessionService,InMemoryStorage

model = GroqAIModel()
storage = InMemoryStorage()

session_service = SessionService(storage)

session = session_service.create_session(
    user_id="brandon",
    initial_state={
        "user_name": "Brandon Hancock",
        "user_preferences":
            """
            Favorite TV show is Game of Thrones.
            Favorite food is Mexican.
            """
    }
)

agent = Agent(
    model=model,
    output_json=True,
    instruction="""
You are a helpful assistant.

User Name:
{user_name}

User Preferences:
{user_preferences}

Answer using this information and extract the data from user preferences like make key value pair of tv_show = Game of Thrones.
Only Response in JSON format.

""",
    name="Test SESSION",

)

runner = Runner(
    agent,
    session_service
)

response = runner.run(
    user_id="brandon",
    session_id=session.session_id,
    user_message="What is my favorite TV show?"
)

print("\nResponse:")
print(response)

updated_session = session_service.get_session(
    "brandon",
    session.session_id
)

print("\nState:")
print(updated_session.state)

print("\nHistory:")
for msg in updated_session.history:
    print(msg) 




============== SESSION STATE ============ sql state




from myadk import Agent, Runner, GroqAIModel
from myadk.session import SessionService, SQLiteStorage

# Create model
model = GroqAIModel()

# Use SQLite instead of memory
storage = SQLiteStorage("sessions.db")

# Session service remains the same
session_service = SessionService(storage)

# Create a new session
session = session_service.create_session(
    user_id="brandon",
    initial_state={
        "user_name": "Brandon Hancock",
        "user_preferences": """
Favorite TV show is Game of Thrones.
Favorite food is Mexican.
"""
    }
)

print("Created Session:", session.session_id)

# Create agent
agent = Agent(
    model=model,
    output_json=True,
    name="Test SESSION",
    instruction="""
You are a helpful assistant.

User Name:
{user_name}

User Preferences:
{user_preferences}

Answer using this information and extract the data from
user preferences as key-value pairs.

Example:
tv_show = Game of Thrones
food = Mexican

Respond ONLY with valid JSON.
"""
)

# Create runner
runner = Runner(
    agent=agent,
    session_service=session_service
)

# Run agent
response = runner.run(
    user_id="brandon",
    session_id=session.session_id,
    user_message="What is my favorite TV show?"
)

print("\nResponse:")
print(response)

# Load session again from SQLite database
updated_session = session_service.get_session(
    user_id="brandon",
    session_id=session.session_id
)

print("\nState loaded from SQLite:")
print(updated_session.state)

print("\nHistory loaded from SQLite:")
for msg in updated_session.history:
    print(msg)