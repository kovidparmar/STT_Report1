import pandas as pd

# Load Part (d) CSV
df = pd.read_csv("/home/set-iitgn-vm/Downloads/stt_lab2/bugfix_commits_with_llm.csv")

# Define keywords for precision
keywords = ["fix", "bug", "error", "resolve", "crash", "off-by-one"]

# Label messages as precise (1) or vague (0)
df["Precise"] = df["Message"].apply(lambda x: 1 if any(k in str(x).lower() for k in keywords) else 0)

# Compute hit rate
total_commits = len(df)
precise_commits = df["Precise"].sum()
hit_rate = (precise_commits / total_commits) * 100

print(f"Total commits: {total_commits}")
print(f"Precise commits: {precise_commits}")
print(f"Developer message hit rate: {hit_rate:.2f}%")
