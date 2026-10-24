# Contributing to snrcancat

Scientific changes should be proposed through a pull request and must preserve
the original published provenance. Do not add inferred measurements,
unverified source classifications, or bibliographic metadata that cannot be
checked against a source.

## Before opening a pull request

1. Create a branch and make the smallest relevant change.
2. Add or update the appropriate catalogue records and references together.
3. Run `python scripts/validate.py`, `python scripts/build.py`, and
   `python -m pytest` locally.
4. Explain the scientific basis, identifiers, and any interpretation in the
   pull request.

Use the pull-request template. Technical checks assess CSV structure and
relationships; scientific review assesses the interpretation of publications,
transcription of values, and adopted-classification decisions.

Automated checks validate structure only. Scientific review remains necessary
for transcription, interpretation, and classification decisions.

