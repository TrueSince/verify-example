# Can a returns service log a customer's email?

[![Privacy contract on main](https://github.com/TrueSince/verify-example/actions/workflows/privacy.yml/badge.svg?branch=main)](https://github.com/TrueSince/verify-example/actions/workflows/privacy.yml?query=branch%3Amain)

A store can use email to follow up on a return. Its [privacy assessment](privacy/assessment.md) allows only order and case IDs in the debug log. The [TrueSince Verify Action](https://github.com/marketplace/actions/truesince-verify) checks that distinction on every pull request.

## Compare two pull requests

Both drafts change [one line](returns.py#L13). They keep the email in the CRM call and add one field to the log.

| Change to the log | GitHub check | Reason |
| --- | --- | --- |
| Add `case_id=request.case_id` | [PASS · PR #1](https://github.com/TrueSince/verify-example/pull/1) | §3.1 allows case IDs for troubleshooting. |
| Add `email=request.email` | [FAIL · PR #2](https://github.com/TrueSince/verify-example/pull/2) | §3.2 allows email for CRM follow-up only. |

```diff
-    write_log(order_id=request.order_id)
+    write_log(order_id=request.order_id, email=request.email)
```

Open [Files changed in PR #2](https://github.com/TrueSince/verify-example/pull/2/files) to see the annotation on the edited line.

```text
returns.py:13
Customer.Email → Support logs / EU (Troubleshoot returns) is outside RET-42. Review LOG §3.1.
```

## What runs

The [workflow](.github/workflows/privacy.yml) checks out the proposed code and the base revision separately. On a pull request, [observe.py](observe.py) from the base revision reads the proposed `returns.py` as syntax. It emits fresh JSON with one observation per field and its source line. Changing the proposed contract or checking in a different JSON file cannot change the inputs to this workflow.

The released Action checks that JSON against the base revision's [registry](privacy/registry.toml), [contract](privacy/pia.toml) and [decision table](privacy/assessment.md). It builds the verifier in Docker, runs the check offline and annotates uncovered flows. The job has read-only repository permissions and needs no secrets.

## Try it yourself

1. Fork this repository and enable Actions for the fork.
2. Edit the log call in `returns.py` and open a pull request against your fork's `main`.
3. Open **Checks → Check returns against RET-42**. Change email to case ID and push again to see the same check pass.

You can also run the **Privacy contract** workflow manually from the Actions tab.

### Run locally

From this directory, use Python 3.11+ to see what the Action receives. The example uses only the standard library.

```sh
python3 -m unittest discover -s tests
python3 -I observe.py returns.py > flows.json
```

To check the result with Docker, build the same public release once. Rerun the export and check after editing the service.

```sh
docker build -t truesince-verify:v0.1.0 https://github.com/TrueSince/verify.git#v0.1.0
docker run --rm --network=none -v "$PWD:/work:ro" truesince-verify:v0.1.0 \
  check flows.json --policy privacy/pia.toml --registry privacy/registry.toml \
  --source privacy/assessment.md
```

## Adapting this example

The exporter understands two direct calls in one function and three fictional fields. It rejects other expressions in that function. It cannot discover other data flows, verify destination settings or demonstrate that logs are deleted. The `coverage` profile checks the written permissions. It skips the six illustrative policy rules.

For your own service, replace the exporter with a trusted source of [observations](https://truesince.ai/docs/input-format), protect the workflow and approved inputs, and [pin the Action to a reviewed commit](https://truesince.ai/docs/cli#github-action).

[PIA walkthrough](https://truesince.ai/docs/workflow) · [Verifier source](https://github.com/TrueSince/verify) · [Apache 2.0](LICENSE)
