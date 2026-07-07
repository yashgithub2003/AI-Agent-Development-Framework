"""
Convert python function into GroqAI tool
"""
import inspect

def python_to_json_type(annotation):
    mapping = {
        str : "string",
        int : "integer",
        float : "number",
        bool : "boolean",
    }

    return mapping.get(annotation,"string")

class Tool:
    def __init__(self,func):
        self.func = func
        self.name = func.__name__
        self.description = func.__doc__ or ""
        self.schema = self._build_schema()
    
    def _build_schema(self):
        signature = inspect.signature(self.func)
        properties = {}
        required = []

        for name, parameter in signature.parameters.items():
            annotation = parameter.annotation
            properties[name] = {
                "type" : python_to_json_type(annotation)
            }
            required.append(name)
        
        return {
            "type" : "function",
            "function" : {
                "name" : self.name,
                "description" : self.description,
                "parameters" : {
                    "type" : "object",
                    "properties" : properties,
                    "required" : required
                }
            }
        }
    def execute(self,**kwargs):
        return self.func(**kwargs)

def tool(func):
    return Tool(func)
    