import os
import re

start_dir = os.getcwd()
pattern = re.compile(r"url_for\s*\(\s*['\"]upload['\"]")

print(f"Scanning {start_dir} for malformed url_for('upload')...")

for root, dirs, files in os.walk(start_dir):
    for name in files:
        if name.endswith(('.py', '.html')):
            path = os.path.join(root, name)
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                for i, line in enumerate(f, 1):
                    if pattern.search(line):
                        print(f"FOUND in {name} line {i}: {line.strip()}")
                        
print("Scan complete.")
