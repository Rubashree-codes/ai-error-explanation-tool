import os
import re
import cohere
from app import app

def get_cohere_client():
    """Get Cohere AI client"""
    api_key = os.environ.get("COHERE_API_KEY")
    if not api_key:
        app.logger.warning("COHERE_API_KEY not found in environment variables")
        return None
    return cohere.Client(api_key)

def analyze_code_with_ai(code, error_details):
    """
    Use Cohere AI to analyze Python code errors and provide explanations
    """
    try:
        client = get_cohere_client()
        if not client:
            return get_fallback_analysis(error_details)
        
        # Create prompt for AI analysis
        prompt = f"""
        Analyze this Python code error and provide helpful debugging information:

        Code:
        ```python
        {code}
        ```

        Error Details:
        - Error Type: {error_details.get('error_type', 'Unknown')}
        - Error Message: {error_details.get('message', 'Unknown error')}
        - Line Number: {error_details.get('line_number', 'Unknown')}

        Please provide:
        1. A clear explanation of what caused this error
        2. A suggested fix for the code
        3. Two helpful URLs that explain this type of error (use real Python documentation or tutorial sites)

        Format your response as:
        EXPLANATION: [your explanation]
        SUGGESTED_FIX: [the corrected code]
        URLS: [url1, url2]
        """
        
        response = client.generate(
            model='command',
            prompt=prompt,
            max_tokens=500,
            temperature=0.3
        )
        
        return parse_ai_response(response.generations[0].text)
        
    except Exception as e:
        app.logger.error(f"AI analysis error: {e}")
        return get_fallback_analysis(error_details)

def parse_ai_response(response_text):
    """Parse the AI response into structured data"""
    try:
        explanation_match = re.search(r'EXPLANATION:\s*(.*?)(?=SUGGESTED_FIX:|$)', response_text, re.DOTALL)
        fix_match = re.search(r'SUGGESTED_FIX:\s*(.*?)(?=URLS:|$)', response_text, re.DOTALL)
        urls_match = re.search(r'URLS:\s*(.*?)$', response_text, re.DOTALL)
        
        explanation = explanation_match.group(1).strip() if explanation_match else "Unable to generate explanation"
        suggested_fix = fix_match.group(1).strip() if fix_match else "Unable to generate fix"
        
        # Extract URLs
        urls = []
        if urls_match:
            urls_text = urls_match.group(1).strip()
            # Simple URL extraction
            url_pattern = r'https?://[^\s,\])]+'
            urls = re.findall(url_pattern, urls_text)
        
        # Fallback URLs if none found
        if not urls:
            urls = [
                "https://docs.python.org/3/tutorial/errors.html",
                "https://realpython.com/python-debugging-with-pdb/"
            ]
        
        return {
            'explanation': explanation,
            'suggested_fix': suggested_fix,
            'helpful_urls': urls[:2]  # Limit to 2 URLs
        }
        
    except Exception as e:
        app.logger.error(f"Error parsing AI response: {e}")
        return get_fallback_analysis({})

def get_fallback_analysis(error_details):
    """Provide fallback analysis when AI is unavailable"""
    error_type = error_details.get('error_type', '').lower()
    
    explanations = {
        'syntaxerror': "This is a syntax error, which means Python cannot understand your code structure. Check for missing colons, parentheses, or indentation issues.",
        'nameerror': "This error occurs when you try to use a variable or function that hasn't been defined. Make sure you've declared all variables before using them.",
        'indentationerror': "Python uses indentation to define code blocks. Make sure your indentation is consistent throughout your code.",
        'typeerror': "This error happens when you try to use a value in a way that's not compatible with its type. For example, trying to add a string and a number.",
        'indexerror': "You're trying to access an index that doesn't exist in a list or string. Check that your index is within the valid range.",
        'keyerror': "You're trying to access a dictionary key that doesn't exist. Use the 'in' operator to check if a key exists first.",
        'attributeerror': "You're trying to access an attribute or method that doesn't exist for this object type. Check the object's available attributes using dir().",
        'valueerror': "The function received an argument with the correct type but an inappropriate value. Check the input values you're passing to functions.",
        'zerodivisionerror': "You're trying to divide by zero, which is mathematically undefined. Check your divisor values before performing division.",
        'importerror': "Python cannot import the specified module. Make sure the module is installed and the import statement is correct.",
        'modulenotfounderror': "The module you're trying to import doesn't exist. Check the module name spelling or install the required package.",
        'filenotfounderror': "The file you're trying to access doesn't exist. Check the file path and make sure the file exists.",
        'recursionerror': "Your function is calling itself too many times (infinite recursion). Add a proper base case to stop the recursion.",
        'unicodedecodeerror': "There's an issue with text encoding/decoding. Make sure you're using the correct character encoding.",
        'permissionerror': "You don't have permission to access the file or directory. Check file permissions.",
        'oserror': "An operating system related error occurred. This could be file access, network, or system resource issues.",
        'memoryerror': "Your program ran out of memory. Try processing smaller amounts of data or optimizing your code.",
        'keyboardinterrupt': "The program was interrupted by the user (Ctrl+C). This is usually intentional.",
        'assertionerror': "An assertion failed. Check the conditions in your assert statements.",
        'stopiteration': "An iterator has no more items. This usually happens when manually calling next() on an exhausted iterator.",
    }
    
    explanation = explanations.get(error_type, f"A {error_details.get('error_type', 'Python')} error occurred in your code. Check the error message and line number for more details.")
    
    # Provide specific suggestions based on error type
    suggestions = {
        'syntaxerror': "Check for missing colons (:), unmatched parentheses (), brackets [], or quotes. Ensure proper indentation.",
        'nameerror': "Define the variable or function before using it, or check for typos in variable names.",
        'indentationerror': "Use consistent indentation (4 spaces or tabs) throughout your code. Don't mix spaces and tabs.",
        'typeerror': "Check the data types you're working with. Convert between types using int(), str(), float() as needed.",
        'indexerror': "Ensure your index is within range: 0 <= index < len(sequence).",
        'keyerror': "Check if the key exists using 'key in dictionary' before accessing it, or use dictionary.get('key', default_value).",
        'attributeerror': "Check if the object has the attribute using hasattr(), or verify you're calling the correct method name.",
        'valueerror': "Validate input values before passing them to functions. Use try-except blocks for user input validation.",
        'zerodivisionerror': "Add a check: if divisor != 0: before performing division operations.",
        'importerror': "Install the required module using 'pip install module_name' or check the import statement syntax.",
        'modulenotfounderror': "Install the missing module: 'pip install module_name' or check the module name spelling.",
        'filenotfounderror': "Verify the file path is correct and the file exists. Use os.path.exists() to check.",
        'recursionerror': "Add a base case to stop recursion, or use iterative approach instead of recursive.",
    }
    
    suggested_fix = suggestions.get(error_type, "Review the error message and check the indicated line number. Ensure proper syntax, variable declarations, and data types.")
    
    return {
        'explanation': explanation,
        'suggested_fix': suggested_fix,
        'helpful_urls': [
            "https://docs.python.org/3/tutorial/errors.html",
            "https://realpython.com/python-debugging-with-pdb/"
        ]
    }
