import argparse
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from prompts import system_prompt
from call_function import available_functions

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
    print(f"User prompt: {args.user_prompt}")
    print(f"Prompt tokens: {answer.usage_metadata.prompt_token_count}")
    print(f"Response tokens: {answer.usage_metadata.candidates_token_count}")

# Check for function calls in the response
if (answer.candidates and 
    answer.candidates[0].content and 
    answer.candidates[0].content.parts and 
    answer.candidates[0].content.parts[0].function_call):
    for part in answer.candidates[0].content.parts:
        if part.function_call:
            function_call = part.function_call
            args_dict = function_call.args or {}
            print(f"Calling function: {function_call.name}({args_dict})")
else:
    print(answer.text)
