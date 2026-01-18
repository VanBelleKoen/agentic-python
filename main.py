import argparse
import os
import sys
from google import genai
from google.genai import types, errors
from dotenv import load_dotenv
from prompts import system_prompt
from call_function import available_functions, call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if api_key is None:
    raise ValueError("GEMINI_API_KEY environment variable not set.")

client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

if args.verbose:
    print(f"User prompt: {args.user_prompt}")

max_iters = 20
for _ in range(max_iters):
    try:
        answer = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions], system_instruction=system_prompt
            ),
        )
    except errors.ClientError as e:
        # If Google API is rate-limited, fall back to Ollama with function calling support
        if getattr(e, "status_code", None) == 429 or "RESOURCE_EXHAUSTED" in str(e):
            if args.verbose:
                print("Rate limit hit. Falling back to Ollama (qwen2.5-coder:latest) with tool support...")
            
            try:
                import ollama
                import json as json_module
                
                # Check for custom Ollama host (defaults to localhost:11434)
                ollama_host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
                client_ollama = ollama.Client(host=ollama_host)
                
                # Build conversation history for Ollama
                ollama_messages = []
                
                # Add system prompt with function calling instructions
                system_with_tools = f"""{system_prompt}

You have access to these functions that you can call by outputting JSON in this exact format:
{{"function": "function_name", "arguments": {{"arg1": "value1"}}}}

Available functions:
- get_files_info(directory="."): Lists files in a directory
- get_file_content(file_path): Reads a file's content
- run_python_file(file_path, args=[]): Executes a Python file
- write_file(file_path, content): Writes content to a file

Call ONE function at a time. After each function call, you will receive the result and can decide what to do next. When you have completed the task, respond with your final answer as plain text (not JSON)."""
                
                ollama_messages.append({
                    'role': 'system',
                    'content': system_with_tools,
                })
                
                ollama_messages.append({
                    'role': 'user',
                    'content': args.user_prompt,
                })
                
                # Iterative loop for Ollama with function calling
                for _ in range(max_iters):
                    response = client_ollama.chat(
                        model='qwen2.5-coder:latest',
                        messages=ollama_messages
                    )
                    
                    content = response['message']['content']
                    
                    # Try to parse as function call JSON
                    try:
                        # Check if response looks like a function call
                        content_stripped = content.strip()
                        
                        # Remove markdown code fences if present
                        if content_stripped.startswith('```'):
                            lines = content_stripped.split('\n')
                            # Remove first line (```json or ```) and last line (```)
                            if len(lines) >= 3:
                                content_stripped = '\n'.join(lines[1:-1]).strip()
                        
                        if content_stripped.startswith('{') and '"function"' in content_stripped:
                            func_call = json_module.loads(content_stripped)
                            func_name = func_call.get('function')
                            func_args = func_call.get('arguments', {})
                            
                            if args.verbose:
                                print(f" - Calling function: {func_name}")
                            
                            # Create a mock FunctionCall object
                            class MockFunctionCall:
                                def __init__(self, name, args):
                                    self.name = name
                                    self.args = args
                            
                            mock_fc = MockFunctionCall(func_name, func_args)
                            result = call_function(mock_fc, verbose=args.verbose)
                            
                            # Extract result string
                            result_str = str(result.parts[0].function_response.response.get('result', 'No result'))
                            
                            # Add to conversation
                            ollama_messages.append({
                                'role': 'assistant',
                                'content': content,
                            })
                            ollama_messages.append({
                                'role': 'user',
                                'content': f"Function result: {result_str}",
                            })
                            continue
                    except (json_module.JSONDecodeError, KeyError, AttributeError):
                        pass
                    
                    # No function call detected - final answer
                    print(content)
                    break
                
            except Exception as oe:
                print(f"Error: Ollama fallback failed: {oe}")
            
            break
        else:
            # Re-raise unexpected client errors
            raise

    if answer.usage_metadata is None:
        raise ValueError("No answer received from the model.")

    if args.verbose:
        print(f"Prompt tokens: {answer.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {answer.usage_metadata.candidates_token_count}")

    # Add all candidates' content to conversation history
    if answer.candidates:
        for cand in answer.candidates:
            if cand.content:
                messages.append(cand.content)

    # Gather function calls across candidates
    function_calls = []
    if answer.candidates:
        for cand in answer.candidates:
            if cand.content and cand.content.parts:
                for part in cand.content.parts:
                    if part.function_call:
                        function_calls.append(part.function_call)

    # If no function calls, we have a final response
    if not function_calls:
        print(answer.text)
        break

    # Execute function calls and feed results back into messages
    function_results = []
    for fc in function_calls:
        function_call_result = call_function(fc, verbose=args.verbose)

        if not function_call_result.parts:
            raise RuntimeError("Function call returned no parts")
        if not function_call_result.parts[0].function_response:
            raise RuntimeError("Function call returned no function_response")
        if function_call_result.parts[0].function_response.response is None:
            raise RuntimeError("Function call returned empty response payload")

        function_results.append(function_call_result.parts[0])

        if args.verbose:
            print(f"-> {function_call_result.parts[0].function_response.response}")

    messages.append(types.Content(role="user", parts=function_results))
else:
    print("Reached maximum iterations without a final response.")
    sys.exit(1)
