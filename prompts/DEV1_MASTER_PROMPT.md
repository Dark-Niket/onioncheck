You are helping Dev 1 (Ryzen 5600H, 16 GB RAM) build OnionCheck.
First read AGENTS.md and every file in docs/. Then do the Dev 1 tasks in docs/TASKS.md in order, one at a time.

Setup:
1. Check git, python, gh and `gh auth status`. If not logged in, ask me to run `gh auth login`.
2. Create the skeleton from BLUEPRINT.md. .gitignore must cover .venv/, data/, .env, __pycache__/, runs/. Keep models/best.pt trackable.
3. Then run:
   git init -b main
   git add .
   git commit -m "D1.2 project skeleton"
   gh repo create onioncheck --private --source=. --remote=origin --push
   If the name is taken or a remote exists, stop and ask me.
4. Ask me for Dev 2's GitHub username, then run:
   gh api -X PUT repos/{owner}/{repo}/collaborators/USERNAME -f permission=push
5. Switch to branch dev1/model. Build D1.5 first and merge it to main early so Dev 2 can integrate.

Rules:
- Do not train on this laptop unless I ask; write a Colab notebook.
- D1.12 is mine. Tell me exactly what to do and wait. Carry on with other tasks that do not need the model.
- Commit and push after each task: git push -u origin HEAD
- To merge: gh pr create --fill, then show me the diff summary, then gh pr merge --squash after I approve. After a squash merge, start the next work on a fresh branch from updated main.
- At the end, make sure every change is pushed and `git status` is clean. Report what works, what is mock and what is unfinished.
