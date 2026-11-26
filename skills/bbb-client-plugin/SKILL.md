---
name: bbb-client-plugin
description: Develops and tests BigBlueButton HTML5 client plugins, including SDK selection, React extension hooks, plugin manifests, local bundles, and meeting-level loading.
---

# Develop a client plugin

Determine the target server release, then check its client package dependency and the plugin's resolved lockfile. For [4.0.4](https://github.com/bigbluebutton/bigbluebutton/blob/v4.0.4/bigbluebutton-html5/package.json) use SDK [1.0.0-beta.3](https://github.com/bigbluebutton/bigbluebutton-html-plugin-sdk/tree/v1.0.0-beta.3). For [3.0.42](https://github.com/bigbluebutton/bigbluebutton/blob/v3.0.42/bigbluebutton-html5/package.json) use SDK [0.0.105](https://github.com/bigbluebutton/bigbluebutton-html-plugin-sdk/tree/v0.0.105). Use the tagged SDK hook definitions and sample source for the target. Treat the SDK default-branch version table and template defaults as hints.

1. Find an extension point in the matching sample and check the manifest and entry-point contract in the [plugin guide](https://docs.bigbluebutton.org/plugins/) or [3.0 guide](https://docs.bigbluebutton.org/3.0/plugins/). Keep SDK changes, plugin changes, and core client changes scoped to their respective repositories.
2. Confirm available scripts in the sample or project's package metadata. For the tagged actions-bar sample, install the locked dependencies with `npm ci` where a lockfile is present, run `npm start` for iteration or `npm run build-bundle` for the bundle. Verify the manifest and entry point in the served output. Remove or replace sample placeholder URLs with test endpoints where needed.
3. Use a meeting-scoped `pluginManifests` entry with a disposable BigBlueButton server. Verify the server can fetch the manifest and the joining browser can fetch the bundle. A loopback URL depends on which process resolves it. Check the server logs for manifest fetch errors and the browser network and console for bundle errors.
4. Join a test meeting, exercise the UI in its documented role, and compare with a control meeting started without the manifest. Use the matching sample tests for reliable UI selectors. Record the server tag, SDK version, and result.
