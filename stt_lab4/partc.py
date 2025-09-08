from pydriller import Repository
import csv
import difflib

def clean_diff(diff_text):
    lines = diff_text.split('\n')
    filtered_lines = [line for line in lines if line.strip() != '']
    return '\n'.join(filtered_lines)

def histogram_diff(old_code, new_code):
    def preprocess(text):
        return [line.strip() for line in text.split('\n') if line.strip() != '']

    old_lines = preprocess(old_code)
    new_lines = preprocess(new_code)

    diff_lines = list(difflib.unified_diff(old_lines, new_lines, lineterm=''))
    return '\n'.join(diff_lines)

def analyze_repo(repo_url, writer):
    for commit in Repository(repo_url, clone_repo_to=None).traverse_commits():
        parent_sha = commit.parents[0] if commit.parents else None
        for mod in commit.modified_files:
            old_path = mod.old_path if mod.old_path else ''
            new_path = mod.new_path if mod.new_path else ''

            diff_myers = mod.diff or ''
            diff_myers_clean = clean_diff(diff_myers)

            old_code = mod.source_code_before or ''
            new_code = mod.source_code or ''
            diff_hist = histogram_diff(old_code, new_code)

            writer.writerow({
                'old_file_path': old_path,
                'new_file_path': new_path,
                'commit_sha': commit.hash,
                'parent_commit_sha': parent_sha,
                'commit_message': commit.msg,
                'diff_myers': diff_myers_clean,
                'diff_histogram': diff_hist
            })

if __name__ == "__main__":
    repos = [
        'https://github.com/adam-p/markdown-here',
        'https://github.com/alamofire/alamofire',
        'https://github.com/AntonOsika/gpt-engineer'
    ]

    output_csv = 'consolidated_repo_analysis.csv'

    with open(output_csv, mode='w', newline='', encoding='utf-8') as csv_file:
        fieldnames = [
            'old_file_path', 'new_file_path', 'commit_sha', 'parent_commit_sha',
            'commit_message', 'diff_myers', 'diff_histogram'
        ]
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()

        for repo_url in repos:
            print(f"Starting analysis for repo: {repo_url}")
            analyze_repo(repo_url, writer)

    print(f"\nAll repositories analyzed. Consolidated CSV saved at: {output_csv}")
