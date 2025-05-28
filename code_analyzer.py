import ast
import traceback
import re
from app import app

def analyze_python_code(code):
    """
    Analyze Python code for syntax errors and runtime issues
    """
    try:
        # First, try to parse the code for syntax errors
        tree = ast.parse(code)
        
        # Try to compile and execute the code to catch runtime errors
        try:
            # Create a restricted environment for execution
            import io
            import sys
            from contextlib import redirect_stdout, redirect_stderr
            
            # Capture output and errors
            stdout_capture = io.StringIO()
            stderr_capture = io.StringIO()
            
            # Create a safe execution environment
            safe_globals = {
                '__builtins__': {
                    'print': print,
                    'len': len,
                    'str': str,
                    'int': int,
                    'float': float,
                    'bool': bool,
                    'list': list,
                    'dict': dict,
                    'tuple': tuple,
                    'set': set,
                    'range': range,
                    'enumerate': enumerate,
                    'zip': zip,
                    'max': max,
                    'min': min,
                    'sum': sum,
                    'abs': abs,
                    'round': round,
                    'type': type,
                    'isinstance': isinstance,
                    'hasattr': hasattr,
                    'getattr': getattr,
                    'setattr': setattr,
                }
            }
            
            safe_locals = {}
            
            # Compile the code
            compiled_code = compile(tree, '<string>', 'exec')
            
            # Execute with redirected output to catch runtime errors
            with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
                exec(compiled_code, safe_globals, safe_locals)
            
            # If we reach here, code executed successfully
            output = stdout_capture.getvalue()
            return {
                'has_errors': False,
                'message': 'Code executed successfully',
                'output': output.strip() if output.strip() else None
            }
            
        except NameError as e:
            return {
                'has_errors': True,
                'error_details': {
                    'error_type': 'NameError',
                    'message': str(e),
                    'line_number': getattr(e, 'lineno', None),
                    'column': getattr(e, 'offset', None)
                }
            }
        except AttributeError as e:
            return {
                'has_errors': True,
                'error_details': {
                    'error_type': 'AttributeError',
                    'message': str(e),
                    'line_number': getattr(e, 'lineno', None),
                    'column': getattr(e, 'offset', None)
                }
            }
        except TypeError as e:
            return {
                'has_errors': True,
                'error_details': {
                    'error_type': 'TypeError',
                    'message': str(e),
                    'line_number': getattr(e, 'lineno', None),
                    'column': getattr(e, 'offset', None)
                }
            }
        except ValueError as e:
            return {
                'has_errors': True,
                'error_details': {
                    'error_type': 'ValueError',
                    'message': str(e),
                    'line_number': getattr(e, 'lineno', None),
                    'column': getattr(e, 'offset', None)
                }
            }
        except IndexError as e:
            return {
                'has_errors': True,
                'error_details': {
                    'error_type': 'IndexError',
                    'message': str(e),
                    'line_number': getattr(e, 'lineno', None),
                    'column': getattr(e, 'offset', None)
                }
            }
        except KeyError as e:
            return {
                'has_errors': True,
                'error_details': {
                    'error_type': 'KeyError',
                    'message': str(e),
                    'line_number': getattr(e, 'lineno', None),
                    'column': getattr(e, 'offset', None)
                }
            }
        except ZeroDivisionError as e:
            return {
                'has_errors': True,
                'error_details': {
                    'error_type': 'ZeroDivisionError',
                    'message': str(e),
                    'line_number': getattr(e, 'lineno', None),
                    'column': getattr(e, 'offset', None)
                }
            }
        except ImportError as e:
            return {
                'has_errors': True,
                'error_details': {
                    'error_type': 'ImportError',
                    'message': str(e),
                    'line_number': getattr(e, 'lineno', None),
                    'column': getattr(e, 'offset', None)
                }
            }
        except ModuleNotFoundError as e:
            return {
                'has_errors': True,
                'error_details': {
                    'error_type': 'ModuleNotFoundError',
                    'message': str(e),
                    'line_number': getattr(e, 'lineno', None),
                    'column': getattr(e, 'offset', None)
                }
            }
        except FileNotFoundError as e:
            return {
                'has_errors': True,
                'error_details': {
                    'error_type': 'FileNotFoundError',
                    'message': str(e),
                    'line_number': getattr(e, 'lineno', None),
                    'column': getattr(e, 'offset', None)
                }
            }
        except RecursionError as e:
            return {
                'has_errors': True,
                'error_details': {
                    'error_type': 'RecursionError',
                    'message': 'Maximum recursion depth exceeded',
                    'line_number': getattr(e, 'lineno', None),
                    'column': getattr(e, 'offset', None)
                }
            }
        except Exception as e:
            # Catch any other runtime errors
            return {
                'has_errors': True,
                'error_details': {
                    'error_type': type(e).__name__,
                    'message': str(e),
                    'line_number': getattr(e, 'lineno', None),
                    'column': getattr(e, 'offset', None)
                }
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
    except Exception as e:
        # Catch parsing errors
        return {
            'has_errors': True,
            'error_details': {
                'error_type': type(e).__name__,
                'message': str(e),
                'line_number': getattr(e, 'lineno', None),
                'column': getattr(e, 'offset', None)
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
