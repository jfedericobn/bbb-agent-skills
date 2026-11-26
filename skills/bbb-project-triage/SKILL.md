---
name: bbb-project-triage
description: Identifies unfamiliar or mixed BigBlueButton checkouts, HTML5 client plugins, API integrations, Moodle activities, and Scalelite, and reports local version evidence and uncertainty.
---

# Inspect a project

Run `python3 <this-skill-directory>/scripts/detect.py <workspace>`. Use [the report contract](references/report.md) to interpret findings. Pass `--deployed-version` only when you already have separate deployment evidence. Use a narrower path when a workspace is large or the owning component is ambiguous.

The detector uses bounded reads of local metadata and Git refs. It reports evidence without running application code, contacting a deployment, or reading credentials. Corroborate candidates before selecting commands. Compare any plugin dependency and lockfile with the target server's tagged `bigbluebutton-html5/package.json`. An SDK dependency alone cannot establish the deployed BigBlueButton version.

For Moodle, compare the activity location and source branch, then invoke the Moodle project triage skill for Moodle-specific version and plugin details.
