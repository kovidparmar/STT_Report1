import csv
from pydriller import Repository

OUTPUT_CSV = "bugfix_commits.csv"

BUG_KEYWORDS = ["fixed", "bug", "fixes", "fix", "crash", "solves", "resolver", 
    "resolves", "issue", "issues", "regression", "fall back", "assertion", "coverity", 
    "reproducible", "stack-wanted", "steps-wanted", "testcase", "failure", "fail", 
    "npe", "nullpointer", "except", "broken", "differential testing", "error", "hang", 
    "test fix", "steps to reproduce", "leak", "stack trace", "heap overflow", 
    "freeze", "problem", "overflow", "avoid", "workaround", "break", "stop"]

def is_bugfix_commit(msg: str) -> bool:
    """Check if commit message indicates a bug fix."""
    if msg is None:
        return False
    msg_lower = msg.lower()
    return any(keyword in msg_lower for keyword in BUG_KEYWORDS)

def extract_bugfix_commits(repo_path: str):
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Hash", "Message", "Parent Hashes", "Is Merge Commit", "Modified Files"])
        
        for commit in Repository(repo_path).traverse_commits():
            if is_bugfix_commit(commit.msg):
                writer.writerow([
                    commit.hash,
                    commit.msg,
                    ";".join(commit.parents),
                    "Yes" if len(commit.parents) > 1 else "No",
                    ";".join(mod.new_path or mod.old_path for mod in commit.modified_files)
                ])

if __name__ == "__main__":
    repo = "/home/set-iitgn-vm/Downloads/stt_lab2/crawl4ai"
    extract_bugfix_commits(repo)
    print(f"Bug-fixing commits saved to {OUTPUT_CSV}")
