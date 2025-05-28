import ast
import traceback
import re
from app import app

def analyze_python_code(code):
    """
    Analyze Python code for syntax errors and other issues
    """
    try:
        # Try to parse the code
        ast.parse(code)
        
        # If parsing succeeds, code is syntactically correct
        return {
            'has_errors': False,
            'message': 'Code is syntactically correct'
        }
        
    except SyntaxError as e:
        return {
            'has_errors': True,
            'error_details': {
                'error_type': 'SyntaxError',
                'message': str(e.msg),
                'line_number': e.lineno,
                'column': e.offset
            }
        }
    except IndentationError as e:
        return {
            'has_errors': True,
            'error_details': {
                'error_type': 'IndentationError',
                'message': str(e.msg),
                'line_number': e.lineno,
                'column': e.offset
            }
        }
    except Exception as e:
        return {
            'has_errors': True,
            'error_details': {
                'error_type': type(e).__name__,
                'message': str(e),
                'line_number': None,
                'column': None
            }
        }

def generate_flowchart(code):
    """
    Generate a simple text-based flowchart for valid Python code
    """
    try:
        tree = ast.parse(code)
        steps = []
        step_counter = [1]
        
        def add_step(description, node_type="process"):
            steps.append({
                "id": step_counter[0],
                "description": description,
                "type": node_type
            })
            step_counter[0] += 1
        
        def process_node(node):
            if isinstance(node, ast.FunctionDef):
                add_step(f"Define function '{node.name}'", "function")
                for child in node.body:
                    process_node(child)
                    
            elif isinstance(node, ast.If):
                add_step("Check condition (if statement)", "decision")
                add_step("Execute if-block if condition is True", "process")
                if node.orelse:
                    add_step("Execute else-block if condition is False", "process")
                        
            elif isinstance(node, ast.For):
                add_step("Start for loop", "loop")
                add_step("Iterate through each item", "process")
                    
            elif isinstance(node, ast.While):
                add_step("Start while loop", "loop")
                add_step("Continue while condition is True", "process")
                    
            elif isinstance(node, ast.Return):
                add_step("Return value and exit function", "end")
                    
            elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                add_step("Assign value to variable", "process")
                    
            elif isinstance(node, ast.Expr):
                if isinstance(node.value, ast.Call):
                    add_step("Call function or method", "process")
                else:
                    add_step("Execute expression", "process")
        
        # Process all nodes
        add_step("Program starts", "start")
        for node in tree.body:
            process_node(node)
        add_step("Program ends", "end")
        
        return {
            'type': 'visual',
            'steps': steps,
            'summary': f"Code contains {len(tree.body)} main statement(s)"
        }
        
    except Exception as e:
        app.logger.error(f"Flowchart generation error: {e}")
        return {
            'type': 'text',
            'steps': [
                {"id": 1, "description": "Code structure analysis failed", "type": "error"},
                {"id": 2, "description": "Unable to generate flowchart", "type": "error"}
            ],
            'summary': "Code analysis incomplete"
        }
