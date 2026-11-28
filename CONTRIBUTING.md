# Working together in VS Code

This guide is for four teammates. A **clone** is your local copy, a **branch** is your separate line of work, a **commit** is a saved Git checkpoint, a **push** uploads commits, and a **pull request (PR)** asks the team to review changes before they enter `main`.

## Team agreement

- Keep `main` stable enough for the demo. Work on your own branch.
- Open PRs targeting `main`; ask another teammate to review and verify the changes before an authorized maintainer merges.
- Make small commits with one clear purpose. Coordinate before changing shared contracts or files another teammate is editing.
- Never force-push or delete someone else's branch. Do not commit directly to `main` during normal development.
- These are documented team rules, not GitHub-enforced protection. No GitHub permissions or branch protection were changed by this setup.

| Teammate | Local branch | Responsibility |
| --- | --- | --- |
| Member 1 | `team/member-1-frontend` | Frontend |
| Member 2 | `team/member-2-backend-database` | Backend and database |
| Member 3 | `team/member-3-machine-learning` | Machine learning |
| Member 4 | `team/member-4-integration-docs` | Integration and documentation |

All four contribute to documentation and shared contracts. These labels do not create GitHub accounts or grant access. Replace member labels with names in this table when known. Each person creates their own branch in their clone; branches created on one computer are not automatically present on another.

## 0. Publish this workspace setup first (repository owner)

The setup was prepared on `codex/team-workspace`. The four teammate branches in the original workspace were created from the initial `main`; update them from `main` after the setup PR is merged. New clones should create their branches from the updated `main`. Skip this publication section once the setup is already on GitHub and merged.

Before uploading, review the setup files and stage and commit them in VS Code with `chore(workspace): add four-person collaboration setup` if they are not already committed. After explicitly approving the push, the owner can run:

```sh
git push -u origin codex/team-workspace
```

Then open a PR from `codex/team-workspace` to `main`, review it, and have an authorized maintainer merge it. Teammates should follow the instructions below after this setup is on remote `main`. The assistant must ask the owner before performing any push, merge, branch deletion, visibility change, or GitHub permission change.

## 1. Clone with VS Code

1. Have Git and VS Code available and sign in to your own GitHub account when prompted. No application dependencies are needed for this workspace scaffold.
2. In VS Code, open the Command Palette (`Ctrl+Shift+P` on Windows/Linux or `Cmd+Shift+P` on macOS).
3. Choose **Git: Clone**, paste `https://github.com/yashkesari/HACKATHON-PROJECT.git`, choose a parent folder, and open the cloned repository.
4. Select **Terminal > New Terminal**. Run commands from the repository root. Verify the connection:

```sh
git remote -v
git status
```

Set your commit identity for this clone, replacing the examples with your own details. You may use your GitHub-provided private commit email:

```sh
git config user.name "Your Name"
git config user.email "YOUR_GITHUB_COMMIT_EMAIL"
```

Cloning a public repository does not grant push access. If publishing is denied, ask the owner to arrange access; never share passwords or tokens. This setup does not change access permissions.

## 2. Create your branch

Start with a clean working tree (`git status` should show no uncommitted changes):

```sh
git switch main
git pull --ff-only origin main
```

Run only the command for your assigned role:

```sh
# Member 1
git switch -c team/member-1-frontend
# Member 2
git switch -c team/member-2-backend-database
# Member 3
git switch -c team/member-3-machine-learning
# Member 4
git switch -c team/member-4-integration-docs
```

If your local branch already exists, use `git switch BRANCH_NAME` without `-c`. If it exists only on GitHub, run `git fetch origin`, then `git switch --track origin/BRANCH_NAME`. Replace `BRANCH_NAME` with your assigned branch. In this original setup workspace, the four branches already exist locally.

Confirm your branch in VS Code's lower-left status bar or with `git branch --show-current`. Each teammate works in their own clone.

## 3. Edit, review, and commit

1. Edit files in your assigned folder and save them.
2. Open **Source Control** in VS Code and click each changed file to review its diff.
3. Check for API keys, passwords, tokens, personal data, and accidentally generated files. `.gitignore` cannot detect secrets inside normal source files or protect files already tracked by Git.
4. Use the **+** next to each intended file to stage it. Avoid blindly staging everything.
5. Enter a message and click **Commit**. This saves locally; it does not upload anything.

Use `type(scope): short description`:

```text
feat(frontend): add project dashboard
fix(backend): validate missing request fields
docs(ml): explain training data preparation
chore(database): add synthetic seed data
test(shared): cover API response schema
```

Types: `feat` adds a feature, `fix` corrects a bug, `docs` updates instructions, `chore` maintains the workspace, `test` adds checks, and `refactor` restructures code without changing behavior.

For a terminal equivalent, stage specific files, inspect them, and commit:

```sh
git add frontend/README.md
git diff --cached
git commit -m "docs(frontend): explain local setup"
```

Replace the example file and message with what you actually changed.

## 4. Upload your branch and open a PR

After you have reviewed and committed your work, upload your own branch. For member 1:

```sh
git push -u origin team/member-1-frontend
```

Other members substitute their assigned branch name. Later uploads on that same branch use `git push`. VS Code's **Publish Branch** performs the initial upload; **Push** uploads later commits. Prefer these explicit actions while learning rather than **Sync Changes**, which can combine operations.

On GitHub, open the repository, choose **Pull requests > New pull request**, set **base: main** and **compare: your branch**, describe the changes using the template, and request a teammate's review. Further commits pushed to the same branch update the open PR. An authorized maintainer merges only after review and checks. The assistant will not perform these remote actions without the owner's approval.

## 5. Retrieve teammates' updates

First commit your current work, or temporarily save unfinished edits using **Source Control > ... > Stash > Stash (Include Untracked)**. Ignored files remain local. Do not discard work just to switch branches.

In VS Code's terminal, update your local `main`, then bring it into your branch (member 1 shown):

```sh
git switch main
git pull --ff-only origin main
git switch team/member-1-frontend
git merge main
```

Substitute your own branch in the third command. `git merge main` updates your personal branch; it does not merge your work into `main`. If you stashed edits, restore them with **Stash > Pop Latest Stash** after updating and resolve any conflicts. Run relevant component checks, then commit any resolved edits and push your own branch when ready.

If `pull --ff-only` refuses, local and remote history have diverged. Stop and ask the team to inspect it; do not reset or force-push. If your push is rejected because the remote branch moved, run `git fetch origin` and, on your own clean branch, `git merge origin/YOUR_BRANCH_NAME`, resolve conflicts, check, and retry the push.

After a PR is merged, update from `main` before starting another task. For clean PR history (especially after a squash merge), create a new task branch from updated `main`, such as `team/member-1-dashboard-fix`. Leave old branches alone unless the owner approves their deletion.

## 6. Resolve a merge conflict

A conflict means Git needs help combining edits to the same lines. Open the conflicted file in VS Code's Merge Editor. Read both versions and discuss the intended result with the other author; do not automatically accept all of one side. Save the combined result, remove conflict markers, stage the resolved files, and commit the merge. Run relevant checks before pushing. If unsure during a merge, `git merge --abort` cancels that merge; start merges with a clean working tree.

## 7. Secrets and dependencies

Keep real values in ignored local `.env` files. Commit `.env.example`, `.env.sample`, or `.env.template` only with harmless placeholders. Never embed private secrets in frontend code. Do not force-add ignored files. You can check a path with `git check-ignore -v backend/.env`.

If a credential was already committed, ignoring it later does not erase it: notify the owner and revoke/rotate it through its provider. Coordinate any history cleanup with the owner rather than deleting history yourself.

No stack was present at setup time and none was installed. Once the team chooses tools, document actual installation, start, and test commands in the relevant folder README. Commit dependency manifests and lockfiles; do not commit installed dependencies or generated output.
