# from myadk import GroqAIModel

# model = GroqAIModel()

# response = model.chat(
#     messages=[
#         {
#             "role": "user",
#             "content": "What is AI?"
#         }
#     ]
# )

# print(response.content)


# from myadk import tool


# @tool
# def add(a: int, b: int):
#     """
#     Add two numbers.
#     """
#     return a + b


# print(add.name)

# print()

# print(add.description)

# print()

# print(add.schema)

# print()

# print(add.execute(a=10, b=20))


# from myadk import Agent, runner
# from myadk import GroqAIModel
# from myadk import tool,Runner


# @tool
# def add(a: int, b: int):
#     """Add two numbers."""
#     return a + b


# model = GroqAIModel()

# agent = Agent(
#     name="Math Assistant",
#     instruction="You are helpfull assistant. Use tools if available.",
#     model=model,
#     tools=[add]
# )

# runner = Runner(agent)
# while True:
#     user = input("YOU: ")
#     if user.lower() == "exit":
#         break
#     answer = runner.run(user)
#     print()
#     print("ANSWER:  ")
#     print(answer)







# from myadk import (
#     Agent,
#     GroqAIModel,
#     Runner,
#     tool
# )

# from myadk.session import InMemorySessionService


# @tool
# def add(a: int, b: int):
#     """Add two numbers."""
#     return a + b


# model = GroqAIModel()

# agent = Agent(
#     name="Math Assistant",
#     instruction="You are a helpful assistant. Use tools whenever needed.",
#     model=model,
#     tools=[add]
# )

# session_service = InMemorySessionService()

# runner = Runner(
#     agent=agent,
#     session_service=session_service
# )

# session_id = "user1"

# while True:

#     message = input("You : ")

#     if message.lower() == "exit":
#         break

#     response = runner.run(
#         message=message,
#         session_id=session_id
#     )
#     print("\nAssistant:", response)

# for session in session_service.list_sessions():

#     print(session.session_id)

#     print(session.get_messages())

#     print("-" * 40)



# from myadk import Agent,Runner,GroqAIModel
# from myadk.session import SessionService,InMemoryStorage

# model = GroqAIModel()
# storage = InMemoryStorage()

# session_service = SessionService(storage)

# session = session_service.create_session(
#     user_id="brandon",
#     initial_state={
#         "user_name": "Brandon Hancock",
#         "user_preferences":
#             """
#             Favorite TV show is Game of Thrones.
#             Favorite food is Mexican.
#             """
#     }
# )

# agent = Agent(
#     model=model,
#     output_json=True,
#     instruction="""
# You are a helpful assistant.

# User Name:
# {user_name}

# User Preferences:
# {user_preferences}

# Answer using this information and extract the data from user preferences like make key value pair of tv_show = Game of Thrones.
# Only Response in JSON format.

# """,
#     name="Test SESSION",

# )

# runner = Runner(
#     agent,
#     session_service
# )

# response = runner.run(
#     user_id="brandon",
#     session_id=session.session_id,
#     user_message="What is my favorite TV show?"
# )

# print("\nResponse:")
# print(response)

# updated_session = session_service.get_session(
#     "brandon",
#     session.session_id
# )

# print("\nState:")
# print(updated_session.state)

# print("\nHistory:")
# for msg in updated_session.history:
#     print(msg)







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