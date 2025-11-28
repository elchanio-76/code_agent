# run_python_file.py

import os
import subprocess
from .get_files_info import safe_join
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    try:
        full_path = safe_join(working_directory, file_path)
    except ValueError as e:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.exists(full_path):
        return f'Error: File "{file_path}" not found'

    if not full_path.endswith('.py'):
        return f'Error: "{file_path}" is not a Python file.'

    try:
        result = subprocess.run(['python', full_path] + args, capture_output=True, text=True, cwd=working_directory)
        rs = f'STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}' if result.stdout or result.stderr else 'No output produced'
        if result.returncode != 0:
            rs += f'Process exited with code {result.returncode}\n{rs}'
        return rs
        # return result.stdout if result.stdout else result.stderr
    except Exception as e:
        return f'Error executing Python file: {str(e)}'
    
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file with optional arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the Python file to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional arguments to pass to the Python script.",
            ),
        },
    ),
)