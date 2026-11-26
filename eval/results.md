# Pilot verification, November 26, 2026

## Structural

Five skills and five scenario records validated. Seven tool tests cover both scopes across four client layouts, selective and repeat installs, dry runs, conflict and symlink handling, rollback, and mixed project detection. All 18 catalog source URLs returned HTTP 200.

## Project discovery

- Claude Code VS Code extension 2.1.332, bundled runtime. Its initialization response listed all five skills as project commands.
- Codex VS Code extension 26.1120.50957, bundled runtime 0.171.0-alpha.13.2. Its app server listed all five from the project's `.agents/skills` directory.
- Cursor 3.31.15. The Skills panel listed all five once in a project with all four layouts installed.
- VS Code 1.146.0. **Chat: Configure Skills** listed all five in the Copilot-only project. With all four layouts installed, it showed three entries per skill.

These checks cover discovery. Authenticated agent invocation and paired agent trials are pending.

## Functional

The tagged SDK actions-bar sample built successfully for SDK 1.0.0-beta.3 and 0.0.105. Both builds emitted a manifest and JavaScript bundle. On a disposable Ubuntu 24.04 VM with BigBlueButton 4.0.4, the live API accepted create, meeting-info, join, and end requests and rejected an invalid checksum with `checksumError`. The browser observed the actions-bar plugin and its bundle only in the meeting with the manifest. The server's callback URL policy rejected the loopback receiver, so successful meeting-ended callback delivery remains unverified. Recording-ready delivery and verification remain pending.

The separate Ubuntu 22.04 VM installed the 3.0.42 packages. API and browser verification could not finish because the server did not reach API readiness. The SDK 0.0.105 build and static compatibility evidence are available.
