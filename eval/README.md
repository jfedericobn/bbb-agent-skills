# Evaluations

Each JSON scenario supplies setup, prompt, checks, and a verification method. Results belong in [results.md](results.md).

1. **Structural checks.** Validate skill metadata, source catalog, local links, scenarios, installation, and the read-only detector in temporary directories. These can run on every change.
2. **Discovery.** Use disposable Git workspaces with clean client settings and no other installed copy. Check one client at a time, then install all to check for overlapping discovery paths. Record the client version, loaded file path, picker or listing result, and explicit invocation separately. In VS Code, use **Chat: Configure Skills** to inspect project entries before signing in to an agent. Test the Claude Code and Codex VS Code extensions using the project scope.
3. **Functional checks.** Run the API and plugin scenarios with a clean disposable BigBlueButton 4.0 instance on Ubuntu 24.04 and a separate 3.0 instance on Ubuntu 22.04. Use the release-matched official installation guide. Record actual package versions because upstream install channels advance. Use synthetic meetings, scoped test credentials, and a dedicated callback receiver. Record the release, SDK where relevant, prompt, observed outcomes, and cleanup. For agent evaluation, run each scenario with and without the pack in fresh sessions, with the same prompt, fixture, model, and rubric.

An installer result supports placement. A client listing supports discovery. A workflow outcome requires an executed scenario and recorded assertions.
