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
        
        def add_step(description):
            steps.append(f"{step_counter[0]}. {description}")
            step_counter[0] += 1
        
        def process_node(node):
            if isinstance(node, ast.FunctionDef):
                add_step(f"Define function '{node.name}'")
                for child in node.body:
                    process_node(child)
                    
            elif isinstance(node, ast.If):
                add_step("Check condition (if statement)")
                add_step("Execute if-block if condition is True")
                if node.orelse:
                    add_step("Execute else-block if condition is False")
                        
            elif isinstance(node, ast.For):
                add_step("Start for loop")
                add_step("Iterate through each item")
                    
            elif isinstance(node, ast.While):
                add_step("Start while loop")
                add_step("Continue while condition is True")
                    
            elif isinstance(node, ast.Return):
                add_step("Return value and exit function")
                    
            elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                add_step("Assign value to variable")
                    
            elif isinstance(node, ast.Expr):
                if isinstance(node.value, ast.Call):
                    add_step("Call function or method")
        
        # Process all nodes
        add_step("Program starts")
        for node in tree.body:
            process_node(node)
        add_step("Program ends")
        
        return {
            'type': 'text',
            'steps': steps,
            'summary': f"Code contains {len(tree.body)} main statement(s)"
        }
        
    except Exception as e:
        app.logger.error(f"Flowchart generation error: {e}")
        return {
            'type': 'text',
            'steps': ["1. Code structure analysis failed", "2. Unable to generate flowchart"],
            'summary': "Code analysis incomplete"
        }
