import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config import MAX_CHARS
from .utils import validate_path
from google.genai import types


def get_file_content(working_directory, file_path):
    try:
        is_valid, working_dir_abs, target_file = validate_path(working_directory, file_path)
        
        if not is_valid:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(target_file):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        
        with open(target_file, 'r', encoding='utf-8') as f:
            content = f.read(MAX_CHARS)
            
            if f.read(1):
                content += f'\n[...File "{file_path}" truncated at {MAX_CHARS} characters]'
        
        return content
    
    except Exception as e:
        return f"Error: {str(e)}"


# LLM function declaration schema
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads a file's content relative to the working directory, truncating large files",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read, relative to the working directory",
            ),
        },
    ),
)
