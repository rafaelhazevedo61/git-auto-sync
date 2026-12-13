# Changelog

## 0.0.3 — Safe manual pull

- Explicit fast-forward updates for one or all repositories, including paused entries.
- Reject dirty worktrees, wrong branches, divergent histories and in-progress Git operations.
- No unattended pull yet.

## 0.0.2.1 — Manual verification

- Verify one or all repositories, including paused entries, without resuming automatic monitoring.
- Reuse the background worker and prevent overlapping checks per repository.

## 0.0.2 — Remote monitoring

- Background fetch of origin target branch, ahead/behind status, configurable intervals and pause.
- Persistent activity history. No pull or checkout.

## 0.0.1 — Foundation

- Initial Windows desktop application with CustomTkinter.
- Local SQLite repository registry with persistent data.
- Read-only Git inspection (branch and dirty worktree).
- Unit tests, CI, architecture and roadmap.
- No automated Git pulls yet.
