import csv
import sys
import matplotlib.pyplot as plt

# Increase CSV field size limit to max possible on your system
max_int = sys.maxsize
while True:
    try:
        csv.field_size_limit(max_int)
        break
    except OverflowError:
        max_int = int(max_int / 10)

# File extensions / indicators for categories
source_code_ext = ['.py']  # You can add more source code extensions here if needed
test_code_keywords = ['test', 'tests']  # In path or filename for test code
readme_keywords = ['readme']  # Usually README files
license_keywords = ['license']  # Usually LICENSE files

# Counters for mismatches (Discrepancy == 'No')
mismatch_counts = {
    'Source Code': 0,
    'Test Code': 0,
    'README': 0,
    'LICENSE': 0
}

csv_file = '/home/set-iitgn-vm/Downloads/stt_lab4/final_repo_analysis_with_discrepancy.csv'  # Replace with your CSV file path

with open(csv_file, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        discrepancy = row.get('Discrepancy', '').strip().lower()
        old_path = row.get('old_file_path', '').lower()
        new_path = row.get('new_file_path', '').lower()

        # We count mismatches only (Discrepancy == 'no')
        if discrepancy != 'no':
            continue

        # Check if file is Source Code (based on extension)
        if any(old_path.endswith(ext) or new_path.endswith(ext) for ext in source_code_ext):
            mismatch_counts['Source Code'] += 1
            continue

        # Check if file is Test Code (path or filename contains test keywords)
        if any(kw in old_path for kw in test_code_keywords) or any(kw in new_path for kw in test_code_keywords):
            mismatch_counts['Test Code'] += 1
            continue

        # Check if file is README (filename or path contains readme)
        if any(kw in old_path for kw in readme_keywords) or any(kw in new_path for kw in readme_keywords):
            mismatch_counts['README'] += 1
            continue

        # Check if file is LICENSE (filename or path contains license)
        if any(kw in old_path for kw in license_keywords) or any(kw in new_path for kw in license_keywords):
            mismatch_counts['LICENSE'] += 1
            continue

# Print the results
print("Mismatch Counts (Discrepancy == 'No'):")
for category, count in mismatch_counts.items():
    print(f"{category}: {count}")

# Plotting the mismatch counts
categories = list(mismatch_counts.keys())
counts = list(mismatch_counts.values())

plt.figure(figsize=(8, 5))
bars = plt.bar(categories, counts, color=['blue', 'orange', 'green', 'red'])
plt.title('Mismatch Counts by File Type')
plt.xlabel('File Type')
plt.ylabel('# of Mismatches')
plt.grid(axis='y', linestyle='--', alpha=0.7)

# Add counts on top of bars
for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, yval + 0.5, yval, ha='center', va='bottom')

plt.tight_layout()
plt.show()
