import os
from google.genai import types


def safe_join(working_directory: str, directory: str) -> str:
    # Resolve both to canonical, absolute forms
    base = os.path.realpath(working_directory)
    target = os.path.realpath(os.path.join(base, directory))

    # Check containment
    if os.path.commonpath([base]) != os.path.commonpath([base, target]):
        raise ValueError(f"Path escape detected: {directory!r}")

    return target

def get_files_info(working_directory, directory="."):
    try:
        full_path = safe_join(working_directory, directory)
    except ValueError as e:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if not os.path.isdir(full_path):
        return f'Error: "{directory}" is not a directory'

    files_info = []

    try:
        for item in os.scandir(full_path):
            files_info_entry = {}
            files_info_entry["name"] = item.name
            files_info_entry["file_size"] = item.stat().st_size
            files_info_entry["is_dir"] = item.is_dir()
            files_info.append(files_info_entry)
    
    except Exception as e:
        return f"Error: {e}"
    
    files_str = ""
    for file in files_info:
        files_str += f"- {file['name']}: file_size={file['file_size']} bytes, is_dir={file['is_dir']}\n"

    return files_str

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)