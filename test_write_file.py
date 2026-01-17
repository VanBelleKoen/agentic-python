from functions.write_file import write_file

# Test 1: Overwrite lorem.txt
print('Test 1: write_file("calculator", "lorem.txt", "wait, this isn\'t lorem ipsum")')
result = write_file("calculator", "lorem.txt", "wait, this isn't lorem ipsum")
print(result)
print()

# Test 2: Create new file in pkg subdirectory
print('Test 2: write_file("calculator", "pkg/morelorem.txt", "lorem ipsum dolor sit amet")')
result = write_file("calculator", "pkg/morelorem.txt", "lorem ipsum dolor sit amet")
print(result)
print()

# Test 3: Try to write to /tmp (outside working directory)
print('Test 3: write_file("calculator", "/tmp/temp.txt", "this should not be allowed")')
result = write_file("calculator", "/tmp/temp.txt", "this should not be allowed")
print(result)
