import pandas as pd
from pydriller import Repository
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch
import csv
from tqdm import tqdm

# ==========================================================
# CONFIGURATION
# ==========================================================
LOCAL_REPO = "/home/set-iitgn-vm/Downloads/stt_lab2/crawl4ai"
COMMITS_FILE = "/home/set-iitgn-vm/Downloads/stt_lab2/bugfix_commits.csv"
OUTPUT_FILE = "bugfix_commits_with_llm.csv"
MODEL_ID = "mamiksik/CommitPredictorT5"
DIFF_LIMIT = 500  # truncated diff length for LLM input only

# ==========================================================
# Load CommitPredictorT5 model
# ==========================================================
print(f"Initializing model: {MODEL_ID}")
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_ID)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = model.to(device)


# ==========================================================
# LLM helper for commit inference
# ==========================================================
def generate_llm_summary(msg: str, diff: str) -> str:
    """
    Use CommitPredictorT5 to generate a concise fix-type summary.
    Input is developer commit message + truncated diff.
    """
    snippet = (diff or "")[:DIFF_LIMIT]
    context = f"Commit message: {msg}\nDiff: {snippet}"

    enc = tokenizer(
        context,
        return_tensors="pt",
        truncation=True,
        max_length=512
    ).to(device)

    with torch.no_grad():
        gen_out = model.generate(**enc, max_length=64)

    return tokenizer.decode(gen_out[0], skip_special_tokens=True)


# ==========================================================
# Rectifier logic (heuristics from diffs)
# ==========================================================
def identify_action(diff: str) -> str:
    """Infer likely bug-fix action from the diff content."""
    if not diff:
        return "Code change"
    text = diff.lower()
    if "+ if" in text and ("null" in text or "none" in text):
        return "Added null-check"
    if "+ try" in text or "+ except" in text:
        return "Introduced exception handling"
    if "+ return" in text and "- return" in text:
        return "Updated return condition"
    if "+ assert" in text:
        return "Assertion added"
    if "+ log" in text or "+ logger" in text or "+ print" in text:
        return "Introduced logging"
    if "+ def " in text or "- def " in text:
        return "Changed function definition"
    if "+ raise " in text or "- raise " in text:
        return "Altered error handling"
    if "+ import " in text or "- import " in text:
        return "Modified imports"
    return "General logic update"


def identify_component(diff: str) -> str:
    """Extract target function/component name from diff (if visible)."""
    if not diff:
        return "unknown"
    for line in diff.splitlines():
        if "def " in line:
            try:
                return line.split("def ", 1)[1].split("(", 1)[0].strip()
            except Exception:
                continue
        if line.startswith("@@") and "def " in line:
            try:
                frag = line.split("def ", 1)[1]
                return frag.split("(", 1)[0].strip()
            except Exception:
                continue
    return "unknown"


def rectify_message(file: str, dev_msg: str, diff: str) -> str:
    """Build rectified commit message aligned with the diff."""
    action = identify_action(diff)
    component = identify_component(diff)
    return f"{action} in {file} (function: {component}) — {dev_msg}"


# ==========================================================
# Main pipeline
# ==========================================================
def process_commits():
    # Load bug-fix commit hashes & messages
    commit_df = pd.read_csv(COMMITS_FILE)
    commit_hashes = commit_df["Hash"].dropna().astype(str).tolist()
    commit_messages = dict(zip(commit_df["Hash"].astype(str), commit_df["Message"].astype(str)))

    results = []

    repo = Repository(LOCAL_REPO, only_commits=commit_hashes).traverse_commits()
    for commit in tqdm(repo, total=len(commit_hashes), desc="Analyzing commits", unit="commit"):
        chash = str(commit.hash)
        dev_msg = commit_messages.get(chash, commit.msg or "")

        # One-time combined diff for LLM
        merged_diff = "\n".join([mod.diff or "" for mod in commit.modified_files])
        llm_summary = generate_llm_summary(dev_msg, merged_diff)

        # Per-file info
        for mod in commit.modified_files:
            file_name = mod.new_path or mod.old_path or ""
            if not file_name:
                continue

            rectified_msg = rectify_message(file_name, dev_msg, mod.diff or "")

            results.append({
                "Hash": chash,
                "Message": dev_msg,
                "Filename": file_name,
                "Source Before": mod.source_code_before or "",
                "Source After": mod.source_code or "",
                "Diff": mod.diff or "",
                "LLM Summary": llm_summary,
                "Rectified Message": rectified_msg
            })

    # Save structured dataset
    out_df = pd.DataFrame(results, columns=[
        "Hash",
        "Message",
        "Filename",
        "Source Before",
        "Source After",
        "Diff",
        "LLM Summary",
        "Rectified Message"
    ])

    out_df.to_csv(
        OUTPUT_FILE,
        index=False,
        quoting=csv.QUOTE_ALL,
        escapechar="\\"
    )
    print(f"✅ Completed. Stored {len(out_df)} records in {OUTPUT_FILE}")


if __name__ == "__main__":
    process_commits()
