import csv
import sys
import matplotlib.pyplot as plt

csv.field_size_limit(sys.maxsize)  # Increase max field size limit to max allowed by Python

input_csv = '/home/set-iitgn-vm/Downloads/stt_lab4/consolidated_repo_analysis.csv'   # Your CSV file path
output_csv = 'final_repo_analysis_with_discrepancy.csv'

def clean_diff_for_compare(diff_text):
    lines = diff_text.split('\n')
    filtered = [line.strip() for line in lines if line.strip() != '']
    return '\n'.join(filtered)

def null_byte_remover(f):
    for line in f:
        yield line.replace('\0', '')  # Remove null bytes

yes_count = 0
no_count = 0

with open(input_csv, mode='r', encoding='utf-8', errors='replace') as infile, \
     open(output_csv, mode='w', newline='', encoding='utf-8') as outfile:

    cleaned_infile = null_byte_remover(infile)

    reader = csv.DictReader(cleaned_infile)
    fieldnames = reader.fieldnames + ['Discrepancy']  # Add new column

    writer = csv.DictWriter(outfile, fieldnames=fieldnames)
    writer.writeheader()

    for row in reader:
        diff_myers = row.get('diff_myers', '')
        diff_hist = row.get('diff_histogram', '')

        norm_myers = clean_diff_for_compare(diff_myers)
        norm_hist = clean_diff_for_compare(diff_hist)

        discrepancy = "No" if norm_myers == norm_hist else "Yes"

        if discrepancy == "Yes":
            yes_count += 1
        else:
            no_count += 1

        row['Discrepancy'] = discrepancy
        writer.writerow(row)

print(f"Discrepancy analysis done. Output saved at: {output_csv}")
print(f"Counts -> Yes: {yes_count}, No: {no_count}")

# --- Plotting ---
labels = ['Yes', 'No']
counts = [yes_count, no_count]

plt.bar(labels, counts)
plt.xlabel('Discrepancy')
plt.ylabel('Count')
plt.title('Discrepancy (Yes vs No)')
plt.show()
