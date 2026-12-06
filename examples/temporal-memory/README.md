# Temporal Rule Memory

An AI assistant working with portfolio policies needs to answer two different questions:
**What rule applies to that date?** and **What did the system know at the time?**
Using only the latest text can silently mix those two answers.

This small example uses original synthetic portfolio rules and an in-memory SQLite
database. The query runs before any LLM would be called. It returns the answer and
source IDs, or an explicit abstention when no rule applies or equal-priority rules
disagree. No model, credentials, customer data, or network access is needed.

## Run

Python 3.10+ with SQLite 3.25+; no third-party packages for this example:

```sh
python examples/temporal-memory/demo.py --applies-on 2030-03-25 --known-on 2030-03-26
python examples/temporal-memory/demo.py --applies-on 2030-03-25 --known-on 2030-04-10
python -m unittest discover -s examples/temporal-memory -v
```

Both queries ask about March 25. With the information available on March 26,
the pilot exception gives **5 days** (`demo-pilot-v1`). An April 10 correction
shortens the pilot so March 25 falls back to **10 days** (`demo-policy-v1`).
A revision replaces the preceding version of the same rule as of its recorded date;
its effective interval includes the start and excludes the end.

## Scope

This is a reference example, not a production memory service. It assumes policies
are already structured and date precision is one day. Source IDs refer to the
synthetic seed in `demo.py`; the result cites the winning rule, not the complete
revision chain. It does not cover document ingestion, access control, or a
performance or accuracy comparison with other designs. It demonstrates what
ordinary SQLite can do, not that a new database engine is needed.

Next steps: document a benchmark with a conventional SQL control, add test cases for
late-arriving updates and evidence completeness, then evaluate answer quality with
an optional model using the same inputs and context budget.

## License

The files in this example directory are available under the [MIT License](LICENSE).
The license does not extend to the rest of the repository.
