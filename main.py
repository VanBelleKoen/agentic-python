import argparse
import os
import sys
from google import genai
from google.genai import types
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
    answer = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
    )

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
