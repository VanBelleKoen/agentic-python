from google.genai import types
from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.run_python_file import schema_run_python_file, run_python_file
from functions.write_file import schema_write_file, write_file

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ],
)


def call_function(function_call, verbose=False):
    """Dispatch an LLM-emitted function call to our local functions.

    Args:
        function_call: types.FunctionCall with name and args
        verbose: bool – whether to print detailed info

    Returns:
        types.Content with a from_function_response part containing either
        {"result": <string>} or {"error": <string>}.
    """
    # Map names to actual callable functions
    function_map = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
        "write_file": write_file,
    }

    function_name = (getattr(function_call, "name", None) or "").strip()

    # Print per verbosity rules
    if verbose:
        print(f"Calling function: {function_name}({getattr(function_call, 'args', None)})")
    else:
        print(f" - Calling function: {function_name}")

    # Unknown function
    if function_name not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    # Prepare args and inject working directory
    raw_args = getattr(function_call, "args", None)
    try:
        args = dict(raw_args) if raw_args else {}
    except Exception:
        # If conversion failed, fall back to empty dict
        args = {}
    args["working_directory"] = "./calculator"

    # Call function safely; all tool functions return strings
    try:
        result_str = function_map[function_name](**args)
    except Exception as e:
        result_str = f"Error: {e}"

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": result_str},
            )
        ],
    )
