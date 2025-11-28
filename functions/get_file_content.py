from .get_files_info import safe_join
from config import MAX_FILE_SIZE
import os
from google.genai import types

def get_file_content(working_directory, file_path):
    try:
        full_path = safe_join(working_directory, file_path)
    except ValueError as e:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(full_path):
        return f'Error: File not found or is not a regular file: "{file_path}"'

    try:
        with open(full_path, 'r') as file:
            content = file.read()
    except Exception as e:
        return f"Error: {e}"

    if len(content) > MAX_FILE_SIZE:
        content = content[:MAX_FILE_SIZE] + f'[...File "{file_path}" truncated at {MAX_FILE_SIZE} characters]'

    return content

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads the content of a file, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to read, relative to the working directory.",
            ),
        },
    ),
)
