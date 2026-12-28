---
title: Propose a standards-mapping correction
description: Report a wrong mapping to a published standard, or fix it in the SSSOM file.
---

# Propose a standards-mapping correction

Every mapping is pending subject-matter-expert review, so corrections are welcome.

## Report it

Open an issue with the **Standards-mapping correction** template. Name:

- the product or column;
- the identifier it is mapped to now;
- the identifier it should map to, or that it should have no term;
- the primary source that supports the change.

## Fix it in a pull request

1. Find the row in `<pack>/alignment/<standard>.sssom.tsv`. Rows are keyed by `subject_id`: a product
   (`<prefix>:DP001`) or a column (`<prefix>:DP001.column`).
2. Change the row with a human justification (`semapv:ManualMappingCuration` or `semapv:MappingReview`), and put the
   evidence in `comment`. Human rows are never overwritten by the tooling.
3. Check the file and the pack:

   ```bash
   python3.13 -m venv .venv-sssom   # sssom-py needs Python 3.13 or later here
   .venv-sssom/bin/pip install --require-hashes -r requirements/alignment.txt
   .venv-sssom/bin/sssom validate <pack>/alignment/<standard>.sssom.tsv
   python tools/align/check_alignment.py --pack <pack> --write
   python tools/align/check_alignment.py
   ```

   `--write` refreshes `coverage.json`. Commit the refreshed file with your change.
4. Sign off your commit and open the pull request. See [Contributing](../community/contributing.md).

The rules curators follow are in
[`tools/align/CURATION_RULES.md`](https://github.com/Agenticstiger/industry-models/blob/main/tools/align/CURATION_RULES.md).
See [Standards alignment](../concepts/standards-alignment.md) for what the predicates and the `stable` status mean.
