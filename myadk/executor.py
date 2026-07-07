"""
Responsible for executing the tool calls requested by the LLM
"""
import json
class ToolExecutor:
    def __init__(self,tools):
        """
        Create a lookup table
        """
        self.tool_map = {}
        for tool in tools:
            self.tool_map[tool.name] = tool
    def execute(self,tool_call):
        """
        Execute the tool call returned by GroqAI
        """
        function_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        tool = self.tool_map.get(function_name)
        if tool is None:
            raise Exception(
                f"Tool '{function_name} not fount"
            )
        result = tool.execute(**arguments)
        print("--use tool--")
        print(result)
        return result
    