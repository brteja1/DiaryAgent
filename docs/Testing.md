# Testing

Use the installed environment:

```bash
.venv/bin/python -m compileall -q diary_agent.py diary_agent_app scripts
.venv/bin/python -m pytest -q tests/test_diary_agent.py tests/test_contracts.py tests/test_recovery.py
python3 scripts/install.py --check
.venv/bin/python scripts/specification/check_consistency.py --output docs/specification/evidence.json
.venv/bin/python scripts/conformance/check_implementation.py --render-docs
```

Regression and acceptance tests cover verbatim capture in terminal and unattended modes, strict dates, calendar navigation, unique section IDs, byte preservation, explicit tag outcomes, raw metadata, unattended TODO listing, stale selection rejection, mandatory bundled HTFS, foreign-resource rejection, and recorded recovery outcomes. Failure tests observe content and metadata independently. They do not infer rollback from an exception.

D-13 removes tests for retired built-in proposal APIs. Those tests are superseded behavior, not established duplicates. Storage and recovery regressions remain. New tests reject removed CLI actions and exercise exact text storage and the tag-resource boundary.

The finite specification checker implements independent reference models. It reproduces historical conflicts and checks selected current policies over stated finite carriers. It does not call runtime code. The conformance checker compares controlled runtime traces with the mapped obligations and runs the suite. Static inspection, executable comparisons and unchecked scope remain separate in its evidence.

Tests include requirement IDs and claim-to-observation descriptions. Tests and finite checks do not establish universal refinement, arbitrary text semantics, terminal integration, live agent behavior, durability, or concurrency safety. Review mapped changes before refreshing source fingerprints.

Run `.venv/bin/python -m pytest -q tests/test_capture_helper.py` for AGENT-04. The helper tests observe process arguments, real temporary diary bytes, no-change outcomes, rejected inputs and uncertainty without replay. Process dispatch is controlled in these tests; a separate subprocess smoke check is recorded in the task rationale.
