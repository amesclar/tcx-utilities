# Documentation

The [README](../README.md) is the front page: what the package is, the two commands with a transcript
each, install, development and the layout. Everything with more detail lives here.

| Document | What it covers |
| :--- | :--- |
| [product-requirements.md](product-requirements.md) | The requirements record: the request, the TCX input, the command line, both commands, and the cross-cutting sections, each naming the ticket that added it |

Add a new page to the table above rather than growing the README; `pytest tests/test_docs.py` fails when a
page here is not linked from this index, when a relative link points at nothing, or when the README grows
past its limit.
