from functions.get_file_content import get_file_content

# Test 1: Lorem ipsum file (should be truncated)
print('Test 1: get_file_content("calculator", "lorem.txt")')
result = get_file_content("calculator", "lorem.txt")
print(f"Content length: {len(result)} characters")
if "[...File" in result:
    print("✓ File was truncated as expected")
    # Print the last 100 characters to show the truncation message
    print(f"Last 100 characters: ...{result[-100:]}")
else:
    print("✗ File was NOT truncated")
print()

# Test 2: Read main.py
print('Test 2: get_file_content("calculator", "main.py")')
result = get_file_content("calculator", "main.py")
print(result)
print()

# Test 3: Read pkg/calculator.py
print('Test 3: get_file_content("calculator", "pkg/calculator.py")')
result = get_file_content("calculator", "pkg/calculator.py")
print(result)
print()

# Test 4: Try to read /bin/cat (outside working directory)
print('Test 4: get_file_content("calculator", "/bin/cat")')
result = get_file_content("calculator", "/bin/cat")
print(result)
print()

# Test 5: Try to read non-existent file
print('Test 5: get_file_content("calculator", "pkg/does_not_exist.py")')
result = get_file_content("calculator", "pkg/does_not_exist.py")
print(result)
