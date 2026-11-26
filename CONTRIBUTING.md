# Contributing

Edit the canonical skill in `skills/<name>/`. Use portable Agent Skills metadata, keep the trigger specific, and link detailed references from the skill. Commands should come from the affected component and target release.

When a change depends on BigBlueButton behavior, update `catalog.json` with the official docs and matching source. Add or adjust the scenario under `eval/scenarios`. Identify community review conventions in the text. For an upstream discrepancy, include the release and source path in the relevant project's issue or pull request. Use BigBlueButton's private reporting process for suspected upstream security vulnerabilities.

Run `python3 tools/skills.py validate` and `python3 -m unittest discover -s tests -v`. Record results for the checks actually run. For imports, record source, revision, file-specific license, and required notices before adding material.
