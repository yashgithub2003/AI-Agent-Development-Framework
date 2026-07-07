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







from myadk import (
    Agent,
    GroqAIModel,
    Runner,
    tool
)

from myadk.session import InMemorySessionService


@tool
def add(a: int, b: int):
    """Add two numbers."""
    return a + b


model = GroqAIModel()

agent = Agent(
    name="Math Assistant",
    instruction="You are a helpful assistant. Use tools whenever needed.",
    model=model,
    tools=[add]
)

session_service = InMemorySessionService()

runner = Runner(
    agent=agent,
    session_service=session_service
)

session_id = "user1"

while True:

    message = input("You : ")

    if message.lower() == "exit":
        break

    response = runner.run(
        message=message,
        session_id=session_id
    )
    print("\nAssistant:", response)

for session in session_service.list_sessions():

    print(session.session_id)

    print(session.get_messages())

    print("-" * 40)