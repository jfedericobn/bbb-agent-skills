# BigBlueButton Agent Skills

A community-maintained collection of portable skills for developers building on or contributing to BigBlueButton. The pilot targets BigBlueButton **4.0.4**, with **3.0.42** as a compatibility target. See [verification results](eval/results.md) for the current evidence.

| Skill | Use it for |
| --- | --- |
| `bbb-router` | Choose the right component or coordinate work across BigBlueButton and Moodle. |
| `bbb-project-triage` | Inspect an unfamiliar checkout and collect local version evidence. |
| `bbb-api-integration` | Implement meeting calls, request checksums, and callbacks. |
| `bbb-client-plugin` | Choose a matching HTML5 SDK and build and test a client plugin. |
| `bbb-code-review` | Review a change using the component's style, API contracts, and community security guidance. |

## Install

Python 3.10 or later is required. Run the following from this checkout and pass your project root as `--dest`.

```sh
python3 tools/skills.py install --agent all --dest /path/to/project --dry-run
python3 tools/skills.py install --agent all --dest /path/to/project
```

Select a single client with `--agent claude`, `--agent codex`, `--agent cursor`, or `--agent vscode`. Repeat `--agent` to choose multiple layouts, for example `--agent claude --agent codex` when using both VS Code extensions. Repeat `--skill` to select specific skills. The router installs its triage dependency automatically. Omit `--dest` when running from the target project's root, or use `--scope user` to install into your home directory. Identical installed files are kept. For an update, move aside the existing skill directory before installing the new version.

| Client | Project directory | User directory |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `~/.claude/skills/` |
| [OpenAI Codex](https://learn.chatgpt.com/docs/build-skills) | `.agents/skills/` | `~/.agents/skills/` |
| [Cursor](https://cursor.com/docs/skills) | `.cursor/skills/` | `~/.cursor/skills/` |
| [GitHub Copilot in VS Code](https://code.visualstudio.com/docs/agent-customization/agent-skills) | `.github/skills/` | `~/.copilot/skills/` |

Open the target project in the client and start a fresh session. In Claude Code use `/bbb-router`. In Codex use `/skills` or the `$` picker, then choose `bbb-router`. In Cursor check **Customize → Skills** and its Agent chat picker. In Copilot use the VS Code customization view and Copilot Chat's skill commands. VS Code can scan several project directories and show repeated entries after an all-client install. Install only the client layouts you need.

## Contribute

The canonical files are under [skills](skills/). See [contributor guidance](CONTRIBUTING.md), [sources and compatibility](docs/sources.md), and [evaluation instructions](eval/README.md). Recording lifecycle, core development and test tooling, deployment, and Scalelite have routes to their upstream references. They are candidates for dedicated skills after the pilot.

Original pack content is licensed under GPL-3.0-or-later. See [LICENSE](LICENSE).
