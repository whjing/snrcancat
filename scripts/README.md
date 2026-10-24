# Scripts

Run `python scripts/validate.py` to validate the production catalogue. It has
no write side effects and returns nonzero if errors are found. Build and
controlled-import scripts are reserved for later milestones.

Run `python scripts/build.py` to validate and generate website data. Use
`--build-date YYYY-MM-DD` for reproducible metadata; generated files under
`website/data/` are not source data and must not be edited manually.

