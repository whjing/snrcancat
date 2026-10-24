# GitHub configuration

`workflows/validate.yml` validates data, runs pytest, builds the static data,
and verifies generated files for pull requests and pushes to `main`.

`workflows/deploy.yml` validates and builds on `main`, then uses official
GitHub Pages actions with least-privilege permissions. Enable Pages with the
GitHub Actions source in repository settings before the first deployment.

