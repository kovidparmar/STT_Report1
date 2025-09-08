import pandas as pd

INPUT_CSV = "/home/set-iitgn-vm/Downloads/stt_lab3/bugfix_commits_with_llm.csv"
df = pd.read_csv(INPUT_CSV)

# Clean column names
df.columns = df.columns.str.strip()

# Total commits and files
total_commits = df["Hash"].nunique()
total_files = df["Filename"].nunique()

# Average files per commit
avg_files_per_commit = df.groupby("Hash")["Filename"].nunique().mean()

# Distribution of fix types
fix_type_counts = df["LLM Inference (fix type)"].value_counts()

# Most modified files
file_counts = df["Filename"].value_counts().head(10)

# Most modified extensions
df["Extension"] = df["Filename"].str.split(".").str[-1]
ext_counts = df["Extension"].value_counts().head(10)

# REPORT
print("=== Baseline Descriptive Statistics ===")
print(f"Total commits: {total_commits}")
print(f"Total files: {total_files}")
print(f"Average modified files per commit: {avg_files_per_commit:.2f}\n")

print("Distribution of fix types:")
print(fix_type_counts, "\n")

print("Most frequently modified files:")
print(file_counts, "\n")

print("Most frequently modified file extensions:")
print(ext_counts)
