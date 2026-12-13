# Architecture

- Python 3.12+, packaged as a `src/` Python package.
- CustomTkinter for the Windows desktop dashboard.
- SQLite database under `%LOCALAPPDATA%/GitAutoSync` (fallback: home directory).
- `git_service.py` uses the installed Git CLI in **read-only** mode for repository inspection.
- No credentials, tokens or remote URLs are saved.
- Future sync worker: per-repository timer; `git fetch`, clean-tree checks, branch checks, and `git pull --ff-only` on explicitly configured branch.
- All long-running Git operations will execute off the Tk GUI thread.
- Never use `git reset --hard`, `git clean`, forced checkouts, or force pushes.
