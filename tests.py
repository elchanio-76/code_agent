from functions.get_file_content import get_file_content
from functions.write_file import write_file
from functions.run_python_file import run_python_file


read_tests = [
    ["calculator", "main.py"],
    ["calculator", "pkg/calculator.py"],
    ["calculator", "/bin/cat"],
    ["calculator", "pkg/does_not_exist.py"]
]

write_tests = [
    ["calculator", "lorem.txt", "wait, this isn't lorem ipsum"],
    ["calculator", "pkg/morelorem.txt", "lorem ipsum dolor sit amet"],
    ["calculator", "/tmp/temp.txt", "this should not be allowed"]
]

code_tests = [
    ["calculator", "main.py"],
    ["calculator", "main.py", ["3 + 5"]],
    ["calculator", "tests.py"],
    ["calculator", "../main.py"],
    ["calculator", "nonexistent.py"],
    ["calculator", "lorem.txt"]
]
for test in code_tests:
    if len(test) == 3:
        result=run_python_file(test[0], test[1], test[2])
    else:
        result=run_python_file(test[0], test[1])
    print(result)
    print("="*30)