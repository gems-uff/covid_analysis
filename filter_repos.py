import pandas as pd

from utils import FILTERED_PROJECTS_FILE, PROJECTS_FILE

def main():
    df = pd.read_excel(PROJECTS_FILE)

    commits = pd.to_numeric(df["commits"], errors="coerce")
    prs = pd.to_numeric(df["pullRequests"], errors="coerce")
    issues = pd.to_numeric(df["issues"], errors="coerce")

    mask = (commits >= 1000) & (prs >= 1000) & (issues >= 20)
    filtered_df = df[mask]

    filtered_df.to_excel(FILTERED_PROJECTS_FILE, index=False)

    print(f"{len(filtered_df)} filtered projects from {PROJECTS_FILE} saved to {FILTERED_PROJECTS_FILE}")


if __name__ == "__main__":
    main()