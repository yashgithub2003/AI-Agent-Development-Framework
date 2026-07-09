"""
Store everything related to agent
"""

class Agent:
    def __init__(self,name,instruction,model,tools=None,output_json=False):
        self.name = name
        self.model = model
        self.instruction = instruction
        self.tools = tools or []
        self.output_json= output_json

    @property
    def tool_schemas(self):
        """
        Return schemas of all tools.
        """
        return [tool.schema for tool in self.tools]

        