import sys

def read_file(path):
    try:
        with open(path, 'rb') as f:
            return f.read()
    except FileNotFoundError:
        print(f"Error: File '{path}' not found.")
    except PermissionError:
        print(f"Error: Permission denied for file '{path}'.")
    except OSError as e:
        print(f"Error: {e}")
    return None

def count_frequencies(data):
    frequency = {}
    for i in data:
        if i not in frequency:
            frequency[i] = 1
        else:
            frequency[i] += 1
    return frequency

def main():
    if len(sys.argv) != 2:
            print("File path error")
            sys.exit(1)
    content = read_file(sys.argv[1])
    if content is None:
        sys.exit(1)
    print(count_frequencies(content))

if __name__ == "__main__":
    main()