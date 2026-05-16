import functions.get_files_info as get_files_info

get_files_info_tests = [
    {"working_directory": "calculator", "directory": "."},
    {"working_directory": "calculator", "directory": "pkg"},
    {"working_directory": "calculator", "directory": "/bin"},
    {"working_directory": "calculator", "directory": "../"},
]

for test in get_files_info_tests:
    result = get_files_info.get_files_info(**test)
    print("Result for '{test[directory]}':")
    print(result)
    print("=" * 30)
