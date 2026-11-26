---
name: bbb-router
description: Routes BigBlueButton core, HTML5 client plugin, API integration, recording, Scalelite, and Moodle activity work when a task crosses components or the owner is unclear.
---

# Route a BigBlueButton task

1. Identify the requested outcome and relevant checkout or deployment. Use `bbb-project-triage` for unfamiliar or mixed checkouts. Record the source version, SDK dependency, and deployed endpoint version separately.
2. Match the task to [the route guide](references/routes.md). Use the target release's documentation and tagged component source for version-sensitive behavior. Ask for the deployment version only when it changes the next action and cannot be established from supplied evidence.
3. Name the component that owns each next step and the smallest useful verification. For cross-component bugs, trace the boundary before proposing changes.

If a named skill is missing, use the relevant official source from the route guide. For Moodle code, follow that project's instructions and matching Moodle branch.
