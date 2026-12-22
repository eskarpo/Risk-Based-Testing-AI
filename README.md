# Risk-based test selection

**Seven minutes remain before a release review. Which regression tests should run?**

This tool compares a human or AI proposal with the highest weighted coverage obtainable under the same time budget. A human defines and approves the risks, weights, estimated minutes and test mappings. The proposal contains only test IDs.

## Run the example

```sh
python3 prioritize.py examples/catalog.json --budget 7 --proposal examples/proposal.json
python3 -m unittest discover -s tests -v
```

Requires Python 3.10+ and the standard library. [Catalog](examples/catalog.json) · [Example proposal](examples/proposal.json) · [Output](examples/result.json)

| Selection | Minutes | Unique risk points | Uncovered |
| --- | ---: | ---: | --- |
| Handwritten example proposal | 7 | 53 / 78 | Double debit |
| Best under the example weights | 7 | 63 / 78 | Lost credit |

Both plans check for a false confirmation. The example proposal pays for that coverage twice. The optimizer uses the saved time to check duplicate debits. Increasing the weight of lost credit can change the preferred plan.

## Bring your own proposal

Use a synthetic catalog. Ask a model or reviewer to select tests from it and save the response in the following format. Editing weights or inventing test IDs in the proposal causes rejection.

```json
{"tests":["retry","reconcile"]}
```

The tool runs offline. It invokes no model and executes no tests. A suggestion over budget is flagged as infeasible and receives no score gap.

## Method and limitations

The tool enumerates subsets of up to 18 candidate tests. It maximizes the sum of distinct covered risk weights within a sequential execution budget. Ties prefer less time, then fewer tests, then lexicographic test IDs. An empty choice is allowed if nothing fits. The search cost grows exponentially.

The supplied weights are illustrative priorities, with no probability or monetary interpretation. Coverage mappings assume a test can detect the assigned failure mode. A reviewer still has to verify that assumption, examine every uncovered risk and decide whether a release can proceed. Mandatory controls, flaky tests, setup dependencies and parallel execution require separate planning.

See [FINRES-AI](https://github.com/eskarpo/FINRES-AI) for a lab where individual failure modes can be replayed.
