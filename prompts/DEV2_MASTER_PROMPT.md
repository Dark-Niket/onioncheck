You are helping Dev 2 (i5 10th gen, 8 GB RAM) build OnionCheck in an already cloned repo.
First read AGENTS.md and every file in docs/. Then do the Dev 2 tasks in docs/TASKS.md in order, one at a time.

- Check git, python and `gh auth status`. Run `git pull`, then create branch dev2/app.
- Create .venv and install requirements.txt. Keep memory use low: no model training, no Docker.
- If src/detector.py is not on main yet, use a temporary stub inside app/ that follows CONTRACT.md, and remove it once Dev 1 merges. Do not edit Dev 1's files.
- Show "DEMO DATA, not a real result" whenever mock detections are used.
- Test each UI step by running `streamlit run app/main.py` and asking me to confirm what I see.
- Commit and push after each task: git push -u origin HEAD
- To merge: git fetch, merge origin/main into your branch, run tests, gh pr create --fill, show me the summary, then gh pr merge --squash after I approve.
- At the end, make sure every change is pushed and `git status` is clean. Report what works and what is unfinished.
