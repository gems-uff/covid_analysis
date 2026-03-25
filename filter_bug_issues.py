import pandas as pd
import re

from utils import ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE, ISSUES_BUGFIX_GROUPED_BY_MONTH_FILE

LABEL_KEYWORDS = [
    "Bug", "kind/bug", "Priority: Critical", "Priority: Medium", "Type-Bug",
    "install-bug", "404", "403", "type: bug", "bug (open source)", "error",
    "contrib: good first bug", "contrib: maybe good first bug", "hotfix",
    "incorrect", "mistake"
]

TEXT_KEYWORDS = [
    "fix", "error", "problem", "invalid", "defect", "500", "404", "403",
    "exception", "bug", "resolve", "does not", "exception thrown", "not able",
    "hotfix", "incorrect", "mistake", "broken", "not work", "not respond",
    "unable to", "failing", "failure", "502", "cannot", "troubleshooting", "wrong"
]

def main():
    print(f"Reading file '{ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE}'...")
    try:
        df = pd.read_excel(ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE)
    except FileNotFoundError:
        print(f"Error: The file '{ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE}' was not found.")
        return

    df.columns = [str(c).lower().strip() for c in df.columns]

    if 'labels' in df.columns:
        df['labels'] = df['labels'].fillna('')
    if 'title' in df.columns:
        df['title'] = df['title'].fillna('')
        
    body_col = 'body' if 'body' in df.columns else 'description' if 'description' in df.columns else None
    if body_col:
        df[body_col] = df[body_col].fillna('')

    labels_pattern = '|'.join([re.escape(w) for w in LABEL_KEYWORDS])
    text_pattern = '|'.join([rf"\b{re.escape(w)}\b" for w in TEXT_KEYWORDS])

    print("Applying bug extraction filters...")
    
    cond_labels = pd.Series(False, index=df.index)
    if 'labels' in df.columns:
        cond_labels = df['labels'].str.contains(labels_pattern, case=False, regex=True, na=False)

    cond_text = pd.Series(False, index=df.index)
    if 'title' in df.columns:
        cond_text = cond_text | df['title'].str.contains(text_pattern, case=False, regex=True, na=False)
    if body_col:
        cond_text = cond_text | df[body_col].str.contains(text_pattern, case=False, regex=True, na=False)

    final_condition = cond_labels | cond_text
    
    bug_issues_df = df[final_condition].copy()

    bug_issues_df.to_excel(ISSUES_BUGFIX_GROUPED_BY_MONTH_FILE, index=False)
    
    print(f"Filtering complete! Found {len(bug_issues_df)} bugfix issues out of {len(df)} total.")
    print(f"File '{ISSUES_BUGFIX_GROUPED_BY_MONTH_FILE}' successfully generated!")

if __name__ == "__main__":
    main()