# Documentation

- **Where a document lives:** the README is the front page and stays under 15 KB — what the package is,
  the two commands with a transcript each, install, development and the layout. The detail lives in
  `docs/`, and `docs/README.md` indexes it: add a page to that index rather than growing the README.
- **The pages this repository has:** `docs/README.md` (the index) and `docs/product-requirements.md`
  (the requirements record). A new page is a new row there, not a new section in the README.
- **The requirements record has fixed section titles.** Each capability is one section, the heading is its
  title on a single line, and the section states the requirement first and then `+` implementation notes,
  each naming the ticket that added it. The titles are `summary`, `tcx input`, `command line`,
  `heart rate summary`, `loop pacing`, `versioning`, `packaging`, `quality and security checks`,
  `testing and documentation`. A capability that arrives or changes joins the matching section; a new
  capability that needs its own section adds it to this list in the same change.
- **The documentation test is the gate:** `pytest tests/test_docs.py` checks that every page in `docs/` is
  linked from the index, that every `# ` heading in the requirements record is a declared title, that the
  README is under its size limit, and that every relative link in those pages resolves. Every feature
  ticket updates its requirements section in the same change (SCRUM-435).
