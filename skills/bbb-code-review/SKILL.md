---
name: bbb-code-review
description: Reviews BigBlueButton core, client plugin, and API integration changes for component coding conventions, access control, credentials, callback handling, and recording access.
---

# Review a BigBlueButton change

1. Establish the component, target release, and diff. Begin with [4.0.4](https://github.com/bigbluebutton/bigbluebutton/tree/v4.0.4) or the compatibility target [3.0.42](https://github.com/bigbluebutton/bigbluebutton/tree/v3.0.42). Select the commands from the touched component's own scripts and configuration. Examples include ESLint in `bigbluebutton-html5`, ESLint and Prettier in `bigbluebutton-tests/playwright`, and RuboCop in `record-and-playback`. Follow the [upstream coding conventions](https://docs.bigbluebutton.org/support/faq/#coding-conventions) and the nearby code where no rule is enforced. Keep formatting changes scoped to the diff.
2. Trace user identity, roles, and resource ownership across the changed boundary. Use the [API reference](https://docs.bigbluebutton.org/development/api/) and tagged source for the contract. Check that API secrets and signing stay server-side, that privileged actions enforce roles on the server, and that callback verification matches its specific mechanism. For Moodle capabilities and contexts, use the Moodle access skill.
3. Apply community review checks where relevant. Check that logs and client bundles omit credentials and session tokens. For recording changes, check listing and playback access independently from publication permissions. Prefer a focused regression assertion with synthetic data. For callback changes, check that rejection leaves state unchanged and valid delivery updates the intended resource.
4. Report material findings with a file and line, consequence, and practical fix or test. Distinguish documented contracts, repository-enforced rules, and community conventions. Follow the [project security policy](https://github.com/bigbluebutton/bigbluebutton/security/policy) for private disclosure of suspected upstream issues.
