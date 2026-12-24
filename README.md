# OnionCheck: batch onion quality grading (SIH26031)

One photo of spread-out onions gives boxes with reasons, a defect count, Grade A % / URS % and a PDF report.

## Team
| Dev | Laptop | Owns |
|---|---|---|
| Dev 1 | Ryzen 5600H, 16 GB | data, model, grading logic, repo setup |
| Dev 2 | i5 10th gen, 8 GB | web app, report, tests, docs |

## How to use this pack (both devs)
1. Install Git, Python 3.11, GitHub CLI (`gh`) and Antigravity CLI.
   - Windows PowerShell: `irm https://antigravity.google/cli/install.ps1 | iex`
   - macOS/Linux: `curl -fsSL https://antigravity.google/cli/install.sh | bash`
2. Run `gh auth login`, then check `agy --version`.
3. **Dev 1 goes first.** Unzip this pack into an empty folder named `onioncheck`, open a terminal there, run `agy` and type:
   `Read prompts/DEV1_MASTER_PROMPT.md and follow it.`
4. Dev 1 sends Dev 2 the repo name (owner/onioncheck).
5. **Dev 2** accepts the GitHub invite, then runs:
   `gh repo clone OWNER/onioncheck`, `cd onioncheck`, `agy`, and types:
   `Read prompts/DEV2_MASTER_PROMPT.md and follow it.`

Read what the agent wants to run before you approve it.

## Run the app (after the build)
    python -m venv .venv
    # Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
    pip install -r requirements.txt
    streamlit run app/main.py

## Note
Ultralytics YOLO is AGPL-3.0 licensed. Fine for a student project; check before any closed or commercial use.
