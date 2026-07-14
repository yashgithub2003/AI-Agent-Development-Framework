# Groq Model Integration

## Overview

`GroqAIModel` is the model client used by **MyADK** to interact with Groq-hosted Large Language Models (LLMs). It provides a simple interface for sending messages, handling tool calls, and generating structured JSON responses.

## Creating a Model Instance

Import and initialize the model client:

```python
from myadk.model import GroqAIModel

model = GroqAIModel()
```

This creates a model client that can communicate with the configured Groq LLM.

---

## Using an API Key

You can provide your Groq API key directly or load it from environment variables.

### Environment Setup

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key_here
```

### Example

```python
from dotenv import load_dotenv
import os

from myadk.model import GroqAIModel

load_dotenv()

model = GroqAIModel(
    api_key=os.getenv("GROQ_API_KEY")
)

response = model.chat(
    messages=[
        {
            "role": "user",
            "content": "What is AI?"
        }
    ]
)

print(response.content)
```

---

# `model.chat()`

The `chat()` method sends messages to the model and returns the generated response.

## Method Signature

```python
model.chat(
    messages: list,
    tools: list | None = None,
    json_mode: bool = False
)
```

## Parameters

| Parameter   | Type   | Required | Description                                                           |
| ----------- | ------ | -------- | --------------------------------------------------------------------- |
| `messages`  | `list` | Yes      | Conversation messages following OpenAI chat format.                   |
| `tools`     | `list` | No       | List of tools available for the model to call.                        |
| `json_mode` | `bool` | No       | Forces the model to return a valid JSON response. Default is `False`. |

---

## Example: Basic Chat

```python
response = model.chat(
    messages=[
        {
            "role": "user",
            "content": "Explain machine learning in simple terms."
        }
    ]
)

print(response.content)
```

---

## Example: Using Tools

```python
tools = [
    {
        "name": "get_weather",
        "description": "Get weather information for a city",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string"
                }
            },
            "required": ["city"]
        }
    }
]

response = model.chat(
    messages=[
        {
            "role": "user",
            "content": "What is the weather in London?"
        }
    ],
    tools=tools
)

print(response.content)
```

---

## Example: JSON Mode

```python
response = model.chat(
    messages=[
        {
            "role": "user",
            "content": "Return information about AI as JSON."
        }
    ],
    json_mode=True
)

print(response.content)
```

Example output:

```json
{
    "topic": "Artificial Intelligence",
    "description": "AI is the simulation of human intelligence by machines."
}
```

---

## Example: Using Tools and JSON Mode Together

```python
response = model.chat(
    messages=[
        {
            "role": "user",
            "content": "Get the weather in Tokyo and return it as JSON."
        }
    ],
    tools=tools,
    json_mode=True
)

print(response.content)
```

---

## Supported Message Format

Messages follow the standard chat completion format:

```python
messages = [
    {
        "role": "system",
        "content": "You are a helpful assistant."
    },
    {
        "role": "user",
        "content": "What is AI?"
    }
]
```

Supported roles:

* `system`
* `user`
* `assistant`
* `tool`

---

## Response Object

The `chat()` method returns a response object.

```python
response = model.chat(messages=messages)

print(response.content)
```

Example:

```python
print(response.content)
# Artificial Intelligence (AI) refers to ...
```




# Creating an Agent with Tools

## Overview

`Agent` is the core component of **MyADK** that combines:

* A language model (`GroqAIModel`)
* Instructions that define the agent's behavior
* Optional tools that the agent can use to perform actions

The `Runner` executes the agent and manages the interaction loop between the user, the model, and available tools.

---

# Architecture

```text
User Input
    ↓
Runner
    ↓
Agent
 ├── Instructions
 ├── Model (GroqAIModel)
 └── Tools
    ↓
LLM decides whether to call a tool
    ↓
Tool Execution
    ↓
Final Response
```

The model automatically determines when a tool should be used based on the user's request and the tool descriptions.

---

# Creating Tools

Tools are regular Python functions decorated with `@tool`.

```python
from myadk.tools import tool

@tool
def add(a: int, b: int):
    """Add two numbers."""
    return a + b
```

## Why Docstrings Matter

The function docstring is sent to the model and helps it understand:

* What the tool does
* When it should be used
* What input parameters it expects

For example:

```python
@tool
def add(a: int, b: int):
    """Add two numbers."""
    return a + b
```

The model learns that this tool should be called whenever the user asks for addition.

---

# Creating a Model

Initialize the Groq model client:

```python
import os
from dotenv import load_dotenv
from myadk.model import GroqAIModel

load_dotenv()

model = GroqAIModel(
    api_key=os.getenv("GROQ_API_KEY")
)
```

---

# Creating an Agent

Create an agent by providing:

* A unique name
* System instructions
* A model instance
* Optional tools

```python
from myadk.agent import Agent

agent = Agent(
    name="Math Assistant",
    instruction="You are a helpful assistant. Use tools if available.",
    model=model,
    tools=[add]
)
```

## Parameters

| Parameter     | Required | Description                                    |
| ------------- | -------- | ---------------------------------------------- |
| `name`        | Yes      | Name of the agent.                             |
| `instruction` | Yes      | System prompt that defines the agent behavior. |
| `model`       | Yes      | Model instance used by the agent.              |
| `tools`       | No       | List of tools available to the agent.          |

---

# Creating a Runner

The `Runner` is responsible for executing the agent.

```python
from myadk.runner import Runner

runner = Runner(agent)
```

The runner:

* Sends user messages to the model.
* Handles tool execution automatically.
* Returns the final response.

---

# Complete Example

```python
import os
import asyncio
from dotenv import load_dotenv

from myadk.agent import Agent
from myadk.runner import Runner
from myadk.model import GroqAIModel
from myadk.tools import tool

load_dotenv()


@tool
def add(a: int, b: int):
    """Add two numbers."""
    return a + b


model = GroqAIModel(
    api_key=os.getenv("GROQ_API_KEY")
)


agent = Agent(
    name="Math Assistant",
    instruction="You are a helpful assistant. Use tools if available.",
    model=model,
    tools=[add]
)


runner = Runner(agent)


while True:
    user = input("YOU: ")

    if user.lower() == "exit":
        break

    answer = asyncio.run(
        runner.run(user)
    )

    print()
    print("ANSWER:")
    print(answer)
```

---

# Example Interaction

```text
YOU: What is 15 + 27?

ANSWER:
42
```

The model recognizes that addition is required and automatically calls the `add()` tool.

---

```text
YOU: Add 100 and 250

ANSWER:
350
```

---

```text
YOU: Who invented Python?

ANSWER:
Python was created by Guido van Rossum and first released in 1991.
```

For general knowledge questions, the model answers directly without using any tools.

---

# How Tool Calling Works

When a user sends a request:

1. The message is sent to the model.
2. The model checks whether any available tool can help answer the question.
3. If a tool is needed, the model generates a tool call.
4. MyADK executes the tool automatically.
5. The tool result is returned back to the model.
6. The model generates the final response.

```text
User: Add 5 and 10
        ↓
Model decides to call add()
        ↓
add(5, 10)
        ↓
Returns 15
        ↓
Model generates final response
```

---

# Using Multiple Tools

You can register multiple tools in a single agent.

```python
@tool
def add(a: int, b: int):
    """Add two numbers."""
    return a + b


@tool
def multiply(a: int, b: int):
    """Multiply two numbers."""
    return a * b


agent = Agent(
    name="Math Assistant",
    instruction="You are a math assistant.",
    model=model,
    tools=[add, multiply]
)
```

The model automatically selects the correct tool based on the user's request.

---

# Async Execution

`Runner.run()` is asynchronous and must be executed using `await` or `asyncio.run()`.

```python
response = asyncio.run(
    runner.run("What is 5 + 5?")
)
```

Inside an async application:

```python
response = await runner.run(
    "What is 5 + 5?"
)
```

---

# Agent Components Summary

| Component      | Responsibility                             |
| -------------- | ------------------------------------------ |
| `GroqAIModel`  | Communicates with the Groq LLM             |
| `Agent`        | Defines behavior and available tools       |
| `Runner`       | Executes the agent workflow                |
| `@tool`        | Registers callable functions for the model |
| `runner.run()` | Processes user input and returns responses |

---

# Minimal Example

```python
agent = Agent(
    name="Assistant",
    instruction="You are a helpful assistant.",
    model=model
)

runner = Runner(agent)

response = asyncio.run(
    runner.run("What is Artificial Intelligence?")
)

print(response)
```

This creates an agent without any tools and uses the model purely for conversational responses.




# Session Management and Memory

## Overview

MyADK provides a session system that allows agents to maintain:

* Conversation history
* User-specific information
* Preferences and context
* Persistent state across multiple interactions

This enables the agent to provide personalized and context-aware responses.

The session system consists of:

* `SessionService`
* Storage backend (`InMemoryStorage`, Database storage, etc.)
* Session state
* Conversation history

---

# Architecture

```text
User
  ↓
Runner
  ↓
Session Service
  ↓
Session
 ├── State
 ├── History
 └── Metadata
  ↓
Agent
  ↓
Model
```

The `Runner` automatically loads session information before each request and stores updates after the response is generated.

---

# Storage Backends

The session service uses a storage backend to store sessions.

## In-Memory Storage

```python
from myadk.session import InMemoryStorage

storage = InMemoryStorage()
```

This storage keeps all session data in memory and is suitable for:

* Development
* Testing
* Local applications

Since data is stored in memory, it will be lost when the application stops.

---

# Creating a Session Service

Create a `SessionService` using a storage backend.

```python
from myadk.session import SessionService, InMemoryStorage

storage = InMemoryStorage()

session_service = SessionService(storage)
```

The session service manages:

* Session creation
* Session retrieval
* State updates
* Conversation history

---

# Creating a Session

A session belongs to a specific user and may contain an initial state.

```python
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
```

## Parameters

| Parameter       | Description                                 |
| --------------- | ------------------------------------------- |
| `user_id`       | Unique identifier for the user              |
| `initial_state` | Initial session data available to the agent |

---

# Using Session Variables in Instructions

Session values can be injected directly into the agent instruction using template variables.

```python
instruction="""
You are a helpful assistant.

User Name:
{user_name}

User Preferences:
{user_preferences}
"""
```

Before sending the request to the model, MyADK replaces the placeholders with values from the session state.

Example:

```text
User Name:
Brandon Hancock

User Preferences:
Favorite TV show is Game of Thrones.
Favorite food is Mexican.
```

---

# JSON Output Mode

Agents can be configured to always return JSON responses.

```python
agent = Agent(
    model=model,
    output_json=True,
    ...
)
```

This is useful for:

* APIs
* Structured outputs
* Data extraction
* Automation workflows

---

# Creating the Agent

```python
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

Only respond in JSON format.
""",
    name="Test SESSION"
)
```

---

# Creating the Runner

Pass the session service to the runner.

```python
runner = Runner(
    agent,
    session_service
)
```

This allows the runner to:

* Load user sessions
* Store history
* Update session state
* Inject state variables into prompts

---

# Complete Example

```python
import os
import asyncio
from dotenv import load_dotenv

from myadk.agent import Agent
from myadk.runner import Runner
from myadk.model import GroqAIModel
from myadk.session import (
    SessionService,
    InMemoryStorage
)

load_dotenv()

model = GroqAIModel(
    api_key=os.getenv("GROQ_API_KEY")
)

storage = InMemoryStorage()

session_service = SessionService(storage)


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


agent = Agent(
    model=model,
    output_json=True,
    instruction="""
You are a helpful assistant.

User Name:
{user_name}

User Preferences:
{user_preferences}

Answer using this information and extract the data from user preferences
like creating key-value pairs such as:

tv_show = Game of Thrones

Only respond in JSON format.
""",
    name="Test SESSION"
)


runner = Runner(
    agent,
    session_service
)


response = asyncio.run(
    runner.run(
        user_id="brandon",
        session_id=session.session_id,
        user_message="What is my favorite TV show?"
    )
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
for message in updated_session.history:
    print(message)
```

---

# Example Response

```json
{
    "tv_show": "Game of Thrones",
    "answer": "Your favorite TV show is Game of Thrones."
}
```

---

# Accessing Session State

You can retrieve the current session state at any time.

```python
updated_session = session_service.get_session(
    "brandon",
    session.session_id
)

print(updated_session.state)
```

Example:

```python
{
    "user_name": "Brandon Hancock",
    "user_preferences": """
    Favorite TV show is Game of Thrones.
    Favorite food is Mexican.
    """
}
```

---

# Conversation History

Each session automatically stores all messages exchanged during the conversation.

```python
for message in updated_session.history:
    print(message)
```

Example:

```python
{
    "role": "user",
    "content": "What is my favorite TV show?"
}

{
    "role": "assistant",
    "content": {
        "tv_show": "Game of Thrones",
        "answer": "Your favorite TV show is Game of Thrones."
    }
}
```

---

# Updating Session State

Session state can be updated during the conversation.

```python
updated_session.state["favorite_color"] = "Blue"
```

The new value becomes available in future interactions.

```python
instruction="""
Favorite Color:
{favorite_color}
"""
```

---

# Why Sessions Matter

Without sessions:

* Every request is independent.
* The model forgets previous interactions.
* User personalization is not possible.

With sessions:

* Conversations become stateful.
* User preferences persist.
* Responses become personalized.
* Applications can maintain long-term context.

---

# Common Use Cases

Sessions are useful for:

* AI assistants
* Customer support bots
* Personal assistants
* Shopping assistants
* Educational tutors
* Multi-step workflows
* Long-running conversations

---

# Components Summary

| Component         | Responsibility                          |
| ----------------- | --------------------------------------- |
| `InMemoryStorage` | Stores session data in memory           |
| `SessionService`  | Manages sessions and state              |
| `Session`         | Stores state and conversation history   |
| `Runner`          | Loads and updates session data          |
| `Agent`           | Uses session variables during inference |

---

# Session Lifecycle

```text
Create Session
      ↓
Store Initial State
      ↓
User Sends Message
      ↓
Runner Loads Session
      ↓
State Injected Into Prompt
      ↓
Model Generates Response
      ↓
History Updated
      ↓
Session Saved
```




# Persistent Sessions with SQLite Storage

## Overview

While `InMemoryStorage` stores session data only during application runtime, `SQLiteStorage` provides persistent storage using a local SQLite database.

This allows your application to:

* Persist conversations across application restarts
* Store user preferences permanently
* Resume previous conversations
* Build long-running AI assistants
* Maintain conversation history between sessions

---

# InMemoryStorage vs SQLiteStorage

| Feature                      | InMemoryStorage    | SQLiteStorage |
| ---------------------------- | ------------------ | ------------- |
| Data Persistence             | ❌ No               | ✅ Yes         |
| Survives Application Restart | ❌ No               | ✅ Yes         |
| Conversation History         | ✅ Yes              | ✅ Yes         |
| Session State                | ✅ Yes              | ✅ Yes         |
| Production Ready             | ❌ Development Only | ✅ Yes         |
| Requires Database File       | ❌ No               | ✅ Yes         |

---

# Creating SQLite Storage

Replace `InMemoryStorage` with `SQLiteStorage`.

```python
from myadk.session import SQLiteStorage

storage = SQLiteStorage("sessions.db")
```

The database file will automatically be created if it does not already exist.

Example:

```text
project/
│
├── app.py
├── sessions.db
└── .env
```

---

# Creating the Session Service

The `SessionService` API remains exactly the same regardless of the storage backend.

```python
from myadk.session import SessionService

session_service = SessionService(storage)
```

This means you can switch between memory and database storage without changing your application logic.

---

# Creating a Session

Create a new persistent session for a user.

```python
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
```

The session state is immediately saved into the SQLite database.

```python
print("Created Session:", session.session_id)
```

Example output:

```text
Created Session: 7d57b4b6-8f20-4f87-bf64-d765fbb5b8f1
```

---

# Creating the Agent

The agent configuration is identical to in-memory sessions.

```python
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
```

Session variables are automatically injected into the instruction before the request is sent to the model.

---

# Creating the Runner

Provide the session service to the runner.

```python
runner = Runner(
    agent=agent,
    session_service=session_service
)
```

The runner automatically:

* Loads session state from SQLite
* Injects variables into prompts
* Saves conversation history
* Updates session information

---

# Complete Example

```python
import os
import asyncio
from dotenv import load_dotenv

from myadk.agent import Agent
from myadk.runner import Runner
from myadk.model import GroqAIModel
from myadk.session import (
    SessionService,
    SQLiteStorage
)

load_dotenv()

model = GroqAIModel(
    api_key=os.getenv("GROQ_API_KEY")
)

# Persistent SQLite storage
storage = SQLiteStorage("sessions.db")

# Session manager
session_service = SessionService(storage)

# Create session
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

# Execute request
response = asyncio.run(
    runner.run(
        user_id="brandon",
        session_id=session.session_id,
        user_message="What is my favorite TV show?"
    )
)

print("\nResponse:")
print(response)

# Load session from SQLite database
updated_session = session_service.get_session(
    user_id="brandon",
    session_id=session.session_id
)

print("\nState loaded from SQLite:")
print(updated_session.state)

print("\nHistory loaded from SQLite:")
for msg in updated_session.history:
    print(msg)
```

---

# Example Response

```json
{
    "tv_show": "Game of Thrones",
    "answer": "Your favorite TV show is Game of Thrones."
}
```

---

# Retrieving Sessions from SQLite

Sessions can be reloaded even after the application has been restarted.

```python
saved_session = session_service.get_session(
    user_id="brandon",
    session_id=session.session_id
)
```

This allows users to continue conversations exactly where they left off.

---

# Accessing Stored State

```python
print(saved_session.state)
```

Example output:

```python
{
    "user_name": "Brandon Hancock",
    "user_preferences": """
Favorite TV show is Game of Thrones.
Favorite food is Mexican.
"""
}
```

---

# Accessing Conversation History

```python
for message in saved_session.history:
    print(message)
```

Example:

```python
{
    "role": "user",
    "content": "What is my favorite TV show?"
}

{
    "role": "assistant",
    "content": {
        "tv_show": "Game of Thrones",
        "answer": "Your favorite TV show is Game of Thrones."
    }
}
```

---

# Database Persistence Example

## First Run

```text
Created Session: abc123

YOU: What is my favorite TV show?

ANSWER:
{
    "tv_show": "Game of Thrones"
}
```

Application exits.

---

## Second Run

```python
existing_session = session_service.get_session(
    user_id="brandon",
    session_id="abc123"
)
```

The previous session state and history are restored from the database.

```text
YOU: What is my favorite food?

ANSWER:
{
    "food": "Mexican"
}
```

The conversation continues without losing context.

---

# Database File Structure

```text
project/
│
├── app.py
├── .env
├── sessions.db
│
└── myadk/
```

The `sessions.db` file contains:

* Session metadata
* User state
* Conversation history
* Session identifiers

---

# When to Use SQLite Storage

Use `SQLiteStorage` when you need:

* Persistent conversations
* User personalization
* Long-term memory
* Chat history
* Local production deployments
* Development environments requiring persistence

---

# When to Use InMemoryStorage

Use `InMemoryStorage` when you need:

* Fast testing
* Temporary sessions
* Unit tests
* Development experiments

---

# Storage Abstraction

One of the benefits of MyADK is that the storage layer is interchangeable.

```python
# Development
storage = InMemoryStorage()

# Production
storage = SQLiteStorage("sessions.db")
```

No other application code needs to change.

---

# Component Summary

| Component        | Responsibility                         |
| ---------------- | -------------------------------------- |
| `SQLiteStorage`  | Persists sessions in a SQLite database |
| `SessionService` | Manages session lifecycle              |
| `Session`        | Stores state and history               |
| `Runner`         | Loads and saves sessions automatically |
| `Agent`          | Uses session data during inference     |

---

# Session Flow with SQLite

```text
Create Session
      ↓
Store Session in SQLite
      ↓
User Sends Message
      ↓
Runner Loads Session
      ↓
Inject State Into Prompt
      ↓
Generate Response
      ↓
Save History to SQLite
      ↓
Persist Updated Session
```

With `SQLiteStorage`, sessions survive application restarts, making it possible to build persistent and production-ready AI applications using MyADK.



# Sequential Workflows

## Overview

MyADK supports multi-step AI pipelines through `SequentialWorkflow`.

A sequential workflow executes multiple agents one after another, allowing the output of one agent to become the input for the next agent through the shared session state.

This enables you to build:

* Research pipelines
* Content generation workflows
* Data extraction pipelines
* Multi-agent systems
* Planning and execution systems
* Complex AI automations

---

# How Sequential Workflows Work

In a sequential workflow:

1. The first agent processes the user's request.
2. The response updates the session state.
3. The next agent receives the updated state.
4. The process continues until all agents have completed.

```text
User Input
    ↓
Research Agent
    ↓
Session State Updated
    ↓
Question Builder Agent
    ↓
Session State Updated
    ↓
Final Response
```

Unlike a single agent, each step in the workflow specializes in a specific task.

---

# Workflow Components

## Research Agent

The first agent acts as a researcher.

Input:

```text
Artificial Intelligence
```

Output:

```json
{
    "research": "Artificial Intelligence (AI) is the simulation of human intelligence by machines..."
}
```

The generated research is automatically stored in the session state.

---

## Question Builder Agent

The second agent receives the research generated by the previous step.

Instruction:

```text
Research:
{research}
```

Since `research` exists in the session state, it is injected automatically into the prompt.

Example output:

```json
{
    "questions": [
        "What are the main branches of Artificial Intelligence?",
        "How is machine learning different from deep learning?",
        "What are the applications of AI?"
    ]
}
```

---

# Creating Persistent Storage

The workflow uses SQLite storage to persist state between workflow steps.

```python
storage = SQLiteStorage("sessions2.db")

session_service = SessionService(storage)
```

---

# Creating the Session

Initialize the session with default values.

```python
session = session_service.create_session(
    user_id="yash",
    initial_state={
        "user_name": "Yash Hancock",
        "research": "",
        "questions": []
    }
)
```

Initial state:

```json
{
    "user_name": "Yash Hancock",
    "research": "",
    "questions": []
}
```

---

# Creating the Research Agent

```python
agent = Agent(
    model=model,
    output_json=True,
    name="Research Agent",
    instruction="""
You are a helpful assistant.

Answer the given question as you are the Researcher.

Respond ONLY with valid JSON.

{
    "research": "..."
}
"""
)
```

This agent is responsible for generating research content.

---

# Creating the Question Builder Agent

```python
agent2 = Agent(
    model=model,
    output_json=True,
    name="Question Builder",
    instruction="""
You are a helpful assistant.

Research:
{research}

Make possible questions using that research.

Respond ONLY with valid JSON.

{
    "questions": []
}
"""
)
```

This agent consumes the `research` generated by the previous step.

---

# Creating Runners

Each agent requires its own runner.

```python
runner = Runner(
    agent=agent,
    session_service=session_service
)

runner2 = Runner(
    agent=agent2,
    session_service=session_service
)
```

---

# Creating the Workflow

Create a sequential workflow by passing the runners in execution order.

```python
from myadk.workflows import SequentialWorkflow

workflow = SequentialWorkflow([
    runner,
    runner2
])
```

Execution order:

```text
1. Research Agent
2. Question Builder Agent
```

---

# Complete Example

```python
import os
import asyncio
from dotenv import load_dotenv

from myadk.agent import Agent
from myadk.runner import Runner
from myadk.model import GroqAIModel
from myadk.workflows import SequentialWorkflow
from myadk.session import (
    SessionService,
    SQLiteStorage
)

load_dotenv()

model = GroqAIModel(
    api_key=os.getenv("GROQ_API_KEY")
)

storage = SQLiteStorage("sessions2.db")

session_service = SessionService(storage)

session = session_service.create_session(
    user_id="yash",
    initial_state={
        "user_name": "Yash Hancock",
        "research": "",
        "questions": []
    }
)

print("Created Session:", session.session_id)

research_agent = Agent(
    model=model,
    output_json=True,
    name="Research Agent",
    instruction="""
You are a helpful assistant.
Answer the given question as you are the Researcher.

Respond ONLY with valid JSON.

{
    "research": "..."
}
"""
)

question_agent = Agent(
    model=model,
    output_json=True,
    name="Question Builder",
    instruction="""
You are a helpful assistant.

Research:
{research}

Make possible questions using that research.

Respond ONLY with valid JSON.

{
    "questions": []
}
"""
)

research_runner = Runner(
    agent=research_agent,
    session_service=session_service
)

question_runner = Runner(
    agent=question_agent,
    session_service=session_service
)

workflow = SequentialWorkflow([
    research_runner,
    question_runner
])

response = asyncio.run(
    workflow.run(
        user_id="yash",
        session_id=session.session_id,
        user_message="Artificial Intelligence"
    )
)

print("\nResponse:")
print(response)

updated_session = session_service.get_session(
    user_id="yash",
    session_id=session.session_id
)

print("\nState:")
print(updated_session.state)

print("\nHistory:")
for msg in updated_session.history:
    print(msg)
```

---

# Example Workflow Execution

## Step 1: Research Agent

Input:

```text
Artificial Intelligence
```

Output:

```json
{
    "research": "Artificial Intelligence is a field of computer science focused on creating systems capable of performing tasks that normally require human intelligence."
}
```

Session state becomes:

```json
{
    "research": "Artificial Intelligence is a field of computer science focused on creating systems capable of performing tasks that normally require human intelligence.",
    "questions": []
}
```

---

## Step 2: Question Builder Agent

Input:

```text
Research:
Artificial Intelligence is a field of computer science...
```

Output:

```json
{
    "questions": [
        "What is Artificial Intelligence?",
        "What are the applications of AI?",
        "How does machine learning relate to AI?",
        "What are the risks of AI?",
        "What industries use AI today?"
    ]
}
```

Final session state:

```json
{
    "research": "...",
    "questions": [
        "What is Artificial Intelligence?",
        "What are the applications of AI?",
        "How does machine learning relate to AI?",
        "What are the risks of AI?",
        "What industries use AI today?"
    ]
}
```

---

# Accessing Final State

```python
updated_session = session_service.get_session(
    user_id="yash",
    session_id=session.session_id
)

print(updated_session.state)
```

Example output:

```python
{
    "research": "...",
    "questions": [
        ...
    ]
}
```

---

# Why Use Sequential Workflows?

Sequential workflows are useful when tasks depend on previous outputs.

Examples include:

* Research → Summarization
* Research → Question Generation
* Planning → Execution
* Data Extraction → Validation
* Analysis → Report Generation
* Retrieval → Reasoning

---

# Sequential Workflow vs Single Agent

| Feature               | Single Agent | Sequential Workflow |
| --------------------- | ------------ | ------------------- |
| One Task              | ✅            | ✅                   |
| Multi-Step Processing | ❌            | ✅                   |
| Specialized Agents    | ❌            | ✅                   |
| Shared State          | Limited      | ✅                   |
| Pipeline Execution    | ❌            | ✅                   |

---

# Component Summary

| Component            | Responsibility               |
| -------------------- | ---------------------------- |
| `Agent`              | Performs a specific task     |
| `Runner`             | Executes an individual agent |
| `SequentialWorkflow` | Executes runners in order    |
| `SessionService`     | Shares state between agents  |
| `SQLiteStorage`      | Persists workflow state      |

---

# Execution Flow

```text
User Input
    ↓
Research Agent
    ↓
research added to session
    ↓
Question Builder Agent
    ↓
questions added to session
    ↓
Final Result Returned
```

`SequentialWorkflow` allows you to build complex multi-agent systems while keeping each agent focused on a single responsibility.




# Parallel Workflows

## Overview

MyADK provides `ParallelWorkflow` for executing multiple agents simultaneously.

Unlike `SequentialWorkflow`, where each agent waits for the previous one to finish, a `ParallelWorkflow` runs all agents at the same time using asynchronous execution.

This is useful when multiple tasks are independent and can be processed concurrently.

Common use cases include:

* Research and summarization
* Content generation in multiple formats
* Multi-perspective analysis
* Independent data extraction tasks
* Classification and tagging pipelines
* Multi-agent collaboration systems

---

# Sequential vs Parallel Workflows

## Sequential Workflow

```text
Input
  ↓
Agent 1
  ↓
Agent 2
  ↓
Agent 3
```

Each step depends on the previous step.

---

## Parallel Workflow

```text
                 ┌──────────────┐
                 │ Research     │
                 └──────┬───────┘
                        │
User Input ─────────────┼─────────────
                        │
                 ┌──────▼───────┐
                 │ Questions    │
                 └──────────────┘
```

All agents receive the same input and execute simultaneously.

---

# How Parallel Workflows Work

When `workflow.run()` is called:

1. The input is sent to all runners.
2. Each runner executes independently.
3. Results are collected once all agents finish.
4. Session state is updated with the outputs from every agent.

Because the agents execute concurrently, overall latency is reduced compared to running them sequentially.

---

# Creating Persistent Storage

```python
storage = SQLiteStorage("sessions3.db")

session_service = SessionService(storage)
```

SQLite ensures that workflow state and history remain available after application restarts.

---

# Creating a Session

```python
session = session_service.create_session(
    user_id="yash",
    initial_state={
        "user_name": "Yash Hancock",
        "research": "",
        "questions": []
    }
)
```

Initial session state:

```json
{
    "user_name": "Yash Hancock",
    "research": "",
    "questions": []
}
```

---

# Creating the Research Agent

The first agent generates research information.

```python
agent = Agent(
    model=model,
    output_json=True,
    name="Research Agent",
    instruction="""
You are a helpful assistant.
Answer the given question as you are the Researcher.

Respond ONLY with valid JSON.

{
    "research": "..."
}
"""
)
```

Example output:

```json
{
    "research": "Artificial Intelligence is the simulation of human intelligence processes by machines."
}
```

---

# Creating the Question Builder Agent

The second agent generates possible questions from the same user input.

```python
agent2 = Agent(
    model=model,
    output_json=True,
    name="Question Builder",
    instruction="""
You are a helpful assistant.

Make possible questions using that research.

Respond ONLY with valid JSON.

{
    "questions": []
}
"""
)
```

Example output:

```json
{
    "questions": [
        "What is Artificial Intelligence?",
        "How does AI work?",
        "What are the applications of AI?"
    ]
}
```

Unlike sequential workflows, this agent does not wait for the research generated by the first agent.

---

# Creating Runners

Each agent is executed through its own runner.

```python
runner = Runner(
    agent=agent,
    session_service=session_service
)

runner2 = Runner(
    agent=agent2,
    session_service=session_service
)
```

---

# Creating the Parallel Workflow

Pass the runners into `ParallelWorkflow`.

```python
from myadk.workflows import ParallelWorkflow

workflow = ParallelWorkflow([
    runner,
    runner2
])
```

All runners are executed concurrently.

---

# Complete Example

```python
import os
import asyncio
from dotenv import load_dotenv

from myadk.agent import Agent
from myadk.runner import Runner
from myadk.model import GroqAIModel
from myadk.workflows import ParallelWorkflow
from myadk.session import (
    SessionService,
    SQLiteStorage
)

load_dotenv()

model = GroqAIModel(
    api_key=os.getenv("GROQ_API_KEY")
)

storage = SQLiteStorage("sessions3.db")

session_service = SessionService(storage)

session = session_service.create_session(
    user_id="yash",
    initial_state={
        "user_name": "Yash Hancock",
        "research": "",
        "questions": []
    }
)

print("Created Session:", session.session_id)

research_agent = Agent(
    model=model,
    output_json=True,
    name="Research Agent",
    instruction="""
You are a helpful assistant.
Answer the given question as you are the Researcher.

Respond ONLY with valid JSON.

{
    "research": "..."
}
"""
)

question_agent = Agent(
    model=model,
    output_json=True,
    name="Question Builder",
    instruction="""
You are a helpful assistant.

Make possible questions using that research.

Respond ONLY with valid JSON.

{
    "questions": []
}
"""
)

research_runner = Runner(
    agent=research_agent,
    session_service=session_service
)

question_runner = Runner(
    agent=question_agent,
    session_service=session_service
)

workflow = ParallelWorkflow([
    research_runner,
    question_runner
])


async def main():
    response = await workflow.run(
        user_id="yash",
        session_id=session.session_id,
        user_message="Artificial Intelligence"
    )

    print("Response:")
    print(response)


asyncio.run(main())

updated_session = session_service.get_session(
    user_id="yash",
    session_id=session.session_id
)

print("\nState:")
print(updated_session.state)

print("\nHistory:")
for message in updated_session.history:
    print(message)
```

---

# Example Output

## Research Agent Result

```json
{
    "research": "Artificial Intelligence is a branch of computer science focused on building intelligent systems."
}
```

## Question Builder Result

```json
{
    "questions": [
        "What is AI?",
        "How is AI used in healthcare?",
        "What are the limitations of AI?"
    ]
}
```

---

# Final Session State

```json
{
    "user_name": "Yash Hancock",
    "research": "Artificial Intelligence is a branch of computer science focused on building intelligent systems.",
    "questions": [
        "What is AI?",
        "How is AI used in healthcare?",
        "What are the limitations of AI?"
    ]
}
```

---

# Understanding Shared State

All agents in a parallel workflow share the same session.

This means:

* Every agent can read session variables.
* Multiple agents may update session state.
* The workflow merges outputs into a single shared state.

Example:

```text
Research Agent
    ↓
writes "research"

Question Builder
    ↓
writes "questions"

Final Session
    ↓
contains both values
```

---

# When to Use Parallel Workflows

Use `ParallelWorkflow` when:

* Tasks are independent.
* Agents do not depend on each other's output.
* Lower latency is important.
* Multiple analyses are needed simultaneously.

Examples:

* Research + Summarization
* Sentiment Analysis + Entity Extraction
* Translation into multiple languages
* Content generation for multiple platforms
* Multi-agent brainstorming

---

# When to Use Sequential Workflows Instead

Use `SequentialWorkflow` when:

* One agent depends on another agent's output.
* Tasks must occur in order.
* Results need to flow through multiple stages.

Example:

```text
Research
   ↓
Summarization
   ↓
Question Generation
```

---

# Parallel Workflow vs Sequential Workflow

| Feature              | SequentialWorkflow | ParallelWorkflow |
| -------------------- | ------------------ | ---------------- |
| Execution Order      | One after another  | Simultaneously   |
| Agent Dependencies   | Supported          | Not required     |
| Shared Session State | Yes                | Yes              |
| Faster Execution     | No                 | Yes              |
| Pipeline Processing  | Yes                | No               |
| Independent Tasks    | Possible           | Ideal            |

---

# Component Summary

| Component          | Responsibility                |
| ------------------ | ----------------------------- |
| `Agent`            | Performs a single task        |
| `Runner`           | Executes an agent             |
| `ParallelWorkflow` | Runs all runners concurrently |
| `SessionService`   | Manages shared state          |
| `SQLiteStorage`    | Persists workflow data        |

---

# Execution Flow

```text
                    User Input
                         │
         ┌───────────────┼───────────────┐
         │                               │
         ▼                               ▼
 Research Agent                 Question Builder
         │                               │
         └───────────────┬───────────────┘
                         ▼
                 Session State Updated
                         ▼
                    Final Response
```

`ParallelWorkflow` allows MyADK applications to scale horizontally by enabling multiple specialized agents to work on the same problem at the same time.



# Orchestrator Workflow

## Overview

The `Orchestrator Workflow` is an advanced multi-agent pattern where one agent coordinates the work of multiple specialized agents.

Unlike `SequentialWorkflow` and `ParallelWorkflow`, an orchestrator follows a **Plan → Execute → Aggregate** architecture.

The workflow consists of three stages:

1. **Planner Agent** → Breaks the task into smaller independent tasks.
2. **Worker Agents** → Execute the tasks in parallel.
3. **Aggregator Agent** → Combines all worker outputs into a final response.

This pattern is commonly used in:

* Research systems
* Report generation
* Multi-agent reasoning
* Autonomous agents
* Large task decomposition
* Enterprise AI workflows

---

# Architecture

```text
                    User Request
                           │
                           ▼
                  ┌─────────────────┐
                  │ Planner Agent   │
                  └────────┬────────┘
                           │
                    Creates Tasks
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
        ▼                  ▼                  ▼
 ┌────────────┐     ┌────────────┐     ┌────────────┐
 │ Worker 1   │     │ Worker 2   │     │ Worker 3   │
 └─────┬──────┘     └─────┬──────┘     └─────┬──────┘
       │                  │                  │
       └──────────────────┼──────────────────┘
                          ▼
                 ┌────────────────┐
                 │ Aggregator     │
                 └────────────────┘
                          ▼
                   Final Response
```

---

# Step 1: Session Initialization

Create persistent storage and initialize session state.

```python
storage = SQLiteStorage(
    "multiagent.db"
)

session_service = SessionService(
    storage
)

session = session_service.create_session(
    user_id="yash",
    initial_state={
        "tasks": [],
        "worker_results": []
    }
)
```

The session state is shared across all agents in the workflow.

Initial state:

```json
{
    "tasks": [],
    "worker_results": []
}
```

---

# Step 2: Planner Agent

The planner acts as the project manager.

Its responsibility is to decompose a large problem into smaller independent tasks.

```python
planner_agent = Agent(
    model=model,
    output_json=True,
    name="Planner",
    instruction="""
You are an expert project manager.

Break the user's request into exactly
3 independent tasks.

Return JSON only.

{
    "tasks": [
        {
            "description": "...",
            "deliverables": []
        }
    ]
}
"""
)
```

Example planner output:

```json
{
    "tasks": [
        {
            "description": "Explain the history of Artificial Intelligence",
            "deliverables": []
        },
        {
            "description": "Explain major AI technologies",
            "deliverables": []
        },
        {
            "description": "Explain future applications and challenges of AI",
            "deliverables": []
        }
    ]
}
```

---

# Step 3: Worker Agents

Workers are responsible for executing individual tasks.

```python
worker_agent = Agent(
    model=model,
    output_json=True,
    name="Worker",
    instruction="""
You are an expert researcher.

Complete the task.

Return JSON only.

{
    "result": "..."
}
"""
)
```

Each worker receives a different task from the planner.

Example:

```text
Worker 1:
Explain the history of AI.

Worker 2:
Explain major AI technologies.

Worker 3:
Explain future applications of AI.
```

---

# Step 4: Aggregator Agent

The aggregator combines all worker outputs into a final report.

```python
aggregator_agent = Agent(
    model=model,
    output_json=False,
    name="Aggregator",
    instruction="""
Combine all worker outputs
into a final report.

Worker Results:

{worker_results}
"""
)
```

The aggregator receives the results generated by all workers through session state.

---

# Creating Runners

Each agent requires its own runner.

```python
planner_runner = Runner(
    planner_agent,
    session_service
)

worker1 = Runner(
    worker_agent,
    session_service
)

worker2 = Runner(
    worker_agent,
    session_service
)

worker3 = Runner(
    worker_agent,
    session_service
)

aggregator_runner = Runner(
    aggregator_agent,
    session_service
)
```

---

# Planner Execution

The planner is executed first.

```python
plan = await planner_runner.run(
    user_message="""
Create a detailed report
about Artificial Intelligence.
""",
    user_id="yash",
    session_id=session.session_id
)
```

Example result:

```json
{
    "tasks": [
        {
            "description": "History of AI"
        },
        {
            "description": "Modern AI Technologies"
        },
        {
            "description": "Future of AI"
        }
    ]
}
```

---

# Parallel Worker Execution

Workers execute concurrently using `asyncio.gather()`.

```python
worker_results = await asyncio.gather(

    worker1.run(
        user_message=tasks[0],
        user_id="yash",
        session_id=session.session_id
    ),

    worker2.run(
        user_message=tasks[1],
        user_id="yash",
        session_id=session.session_id
    ),

    worker3.run(
        user_message=tasks[2],
        user_id="yash",
        session_id=session.session_id
    )
)
```

Example result:

```json
[
    {
        "result": "History of AI..."
    },
    {
        "result": "Machine Learning and Deep Learning..."
    },
    {
        "result": "Future applications include robotics..."
    }
]
```

Running workers in parallel significantly reduces execution time.

---

# Saving Worker Results

Store worker outputs in the session for later use by the aggregator.

```python
current = session_service.get_session(
    "yash",
    session.session_id
)

current.update_state(
    "worker_results",
    worker_results
)

session_service.save_session(current)
```

Updated session state:

```json
{
    "tasks": [...],
    "worker_results": [...]
}
```

---

# Aggregation Step

Finally, execute the aggregator.

```python
final = await aggregator_runner.run(
    user_message="Generate final report",
    user_id="yash",
    session_id=session.session_id
)
```

The aggregator automatically receives:

```text
Worker Results:

[
    ...
]
```

through template variable injection.

---

# Complete Execution Flow

```text
User Request
      ↓
Planner Agent
      ↓
Generate Tasks
      ↓
Parallel Workers
      ↓
Collect Results
      ↓
Save To Session
      ↓
Aggregator Agent
      ↓
Final Report
```

---

# Example Output

## Planner

```json
{
    "tasks": [
        {
            "description": "History of AI"
        },
        {
            "description": "AI Technologies"
        },
        {
            "description": "Future of AI"
        }
    ]
}
```

---

## Workers

```json
[
    {
        "result": "AI began in the 1950s..."
    },
    {
        "result": "Machine learning, deep learning..."
    },
    {
        "result": "AI will impact healthcare..."
    }
]
```

---

## Aggregator

```text
Artificial Intelligence is a rapidly growing field...

History:
...

Technologies:
...

Future:
...
```

---

# Why Use an Orchestrator?

The orchestrator pattern offers several advantages:

* Handles large and complex tasks.
* Enables specialization among agents.
* Improves scalability.
* Reduces execution time through parallelism.
* Produces higher-quality outputs.

---

# Workflow Comparison

| Workflow              | Execution Style            | Dependency Support | Best For                    |
| --------------------- | -------------------------- | ------------------ | --------------------------- |
| SequentialWorkflow    | Step-by-step               | Yes                | Pipelines                   |
| ParallelWorkflow      | Concurrent                 | No                 | Independent tasks           |
| Orchestrator Workflow | Plan → Execute → Aggregate | Yes                | Complex multi-agent systems |

---

# Common Use Cases

Orchestrator workflows are ideal for:

* Research assistants
* Market analysis
* Financial reports
* Software architecture design
* Competitive intelligence
* Technical documentation
* Multi-agent autonomous systems

---

# Component Summary

| Component        | Responsibility   |
| ---------------- | ---------------- |
| Planner Agent    | Creates tasks    |
| Worker Agents    | Execute tasks    |
| Aggregator Agent | Combines outputs |
| Session Service  | Shares state     |
| SQLite Storage   | Persists data    |
| Runner           | Executes agents  |

---

# Final Architecture

```text
Planner
   ↓
Workers (Parallel)
   ↓
Aggregator
   ↓
Final Result
```

The Orchestrator pattern is one of the most powerful multi-agent architectures and serves as the foundation for many production-grade AI systems built with MyADK.
