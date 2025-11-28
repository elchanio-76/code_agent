import os
from dotenv import load_dotenv
import sys
from google.genai import types
from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.write_file import schema_write_file, write_file
from functions.run_python_file import schema_run_python_file, run_python_file

from config import SYSTEM_PROMPT, WORKING_DIRECTORY

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

from google import genai
client = genai.Client(api_key=api_key)


def call_function(function_call_part, verbose = False):
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")

    if function_call_part.name == "get_files_info":
        function_result = get_files_info(working_directory=WORKING_DIRECTORY, **function_call_part.args)
    elif function_call_part.name == "get_file_content":
        function_result = get_file_content(working_directory=WORKING_DIRECTORY, **function_call_part.args)
    elif function_call_part.name == "write_file":
        function_result = write_file(working_directory = WORKING_DIRECTORY, **function_call_part.args)
    elif function_call_part.name == "run_python_file":
        function_result = run_python_file(working_directory=WORKING_DIRECTORY, **function_call_part.args)
    else:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"error": f"Unknown function: {function_call_part.name}"},
                )
            ],
        )
    
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_call_part.name,
                response={"result": function_result},
            )
        ],
    )


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <prompt> [--verbose]")
        sys.exit(1)
    verbose = False
    for arg in sys.argv[1:]:
        if not arg.startswith("-"):
            prompt = arg
        else:
            if arg == "--verbose":
                verbose = True
            else:
                print(f"Unknown argument: {arg}")
                sys.exit(1)

    messages = [
        types.Content(
            parts=[types.Part(text=prompt)],
            role="user"
        )
    ]

    available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_write_file,
        schema_run_python_file
    ])

    done = False
    count = 0
    while not done and count<20:
        response = client.models.generate_content(
            model="gemini-2.0-flash-001", 
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                tools=[available_functions]
                )
        )
        prompt_tokens = response.usage_metadata.prompt_token_count
        response_tokens = response.usage_metadata.candidates_token_count
        # print(response)
        messages.append(response.candidates[0].content)

        if response.function_calls:
            function_calls = response.function_calls if isinstance(response.function_calls, list) else [response.function_calls]
            
            # Collect all function responses for this turn
            function_response_parts = []
            for f in function_calls:
                print(f"Calling function: {f.name}({f.args})")
                function_call_result = call_function(f, verbose)
                function_response_parts.extend(function_call_result.parts)
                if verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            
            # Append all function responses as a single content block
            messages.append(types.Content(
                role="tool",
                parts=function_response_parts
            ))
        else:
            print(response.text)
        count += 1
        done = response.text is not None and response.function_calls is None

        if verbose:
            print(f"User prompt: {prompt}")
            print(f"Prompt tokens: {prompt_tokens}")
            print(f"Response tokens: {response_tokens}")

if __name__ == "__main__":
    main()
