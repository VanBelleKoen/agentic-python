import os


def validate_path(working_directory, path):
    working_dir_abs = os.path.abspath(working_directory)
    target_path = os.path.normpath(os.path.join(working_dir_abs, path))
    is_valid = os.path.commonpath([working_dir_abs, target_path]) == working_dir_abs
    
    return is_valid, working_dir_abs, target_path
