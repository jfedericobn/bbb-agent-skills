# Detector report

The JSON report includes a scan-limit flag and lists the resolved input path, a supplied deployment version or null, and component candidates with the root, evidence paths, optional Git source ref and BigBlueButton release tag, and optional declared SDK dependency. An empty candidate list means the scanned paths had insufficient evidence. The optional SDK warning applies only when a declared dependency and a known, explicitly supplied deployment target can be compared. Verify resolved versions in the lockfile where applicable.

The detector checks the input, up to five ancestors, direct children of the input, and known Moodle activity paths. A directory scan is bounded and skips hidden directories, symlinks, and common dependency trees. Standalone API clients without recognized dependency metadata may require manual inspection. A branch name is a checkout hint. A release tag is evidence about the source tree.
