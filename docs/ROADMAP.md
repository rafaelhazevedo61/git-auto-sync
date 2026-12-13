# Roadmap

- **0.0.1**: Desktop foundation, SQLite repository registry, Git detection, local status inspection, tests, CI.
- **0.0.2**: Background read-only remote polling, robust branch status and event history.
- **0.0.3**: Safe fast-forward-only pull with no local modifications, retries and cancellation.
- **0.0.4**: Per-repository scheduling, pause/resume, notification center and tray icon.
- **0.0.5**: Windows autostart, settings, signed/unsigned build considerations, packaged executable.
- **0.1.0**: Windows alpha, integration tests and usability pass.

Security rule: never modify tracked local files without confirming the repository is clean, branch matches the target, upstream is trusted and the remote cannot trigger dangerous commands.
