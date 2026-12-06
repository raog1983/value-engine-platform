# Value Engine Platform

An early-stage portfolio decision prototype with a public reference example for
**AI assistants that need to apply changing rules without losing their history**.

## Try Temporal Rule Memory

The [runnable SQLite example](examples/temporal-memory/) shows how a retroactive
correction can change the answer for the same historical date while preserving
what was knowable before the correction. It returns source IDs and abstains
when rules conflict or evidence is missing.

```sh
python -m unittest discover -s examples/temporal-memory -v
```

The example uses synthetic data and needs no model, API key, or third-party packages.

## Existing portfolio prototype

`app.py` is a separate Streamlit prototype of a portfolio dashboard, an outcome
opportunity calculator and a simple NPV/ROI calculator. The dashboard uses illustrative
data. Proxy monetization and efficient-frontier optimization are placeholders.
See [SKILLS_INDEX.md](SKILLS_INDEX.md) for the original plan.

To try the portfolio interface, install `requirements.txt` in a virtual environment
and run `streamlit run app.py`. The SQLite example does not depend on Streamlit.

## License scope

The files under [`examples/temporal-memory/`](examples/temporal-memory/) are
available under the [MIT License](examples/temporal-memory/LICENSE). That license
does not cover the original Streamlit application or other files outside the example.
