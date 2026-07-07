"""
Store everything related to agent
"""

class Agent:
    def __init__(self,name,instruction,model,tools=None):
        self.name = name
        self.model = model
        self.instruction = instruction
        self.tools = tools or []

    @property
    def tool_schemas(self):
        """
        Return schemas of all tools.
        """
        return [tool.schema for tool in self.tools]

        