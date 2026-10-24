# snrcancat — Galactic Supernova Remnant Database

**Project Requirements & Technical Specification**

- Project: Galactic Supernova Remnant Database (snrcancat)
- Version: 0.1.0
- Status: Initial Development Specification
- Primary Language: English (website, code, documentation)
- Development Language: Python, JavaScript, HTML, CSS
- Hosting: GitHub Pages
- License: To be determined
- Scope: Galactic supernova remnants and candidates, with future extragalactic extensibility

---

# 1. Project Overview

## 1.1 Background

Supernova remnants (SNRs) are important laboratories for studying supernova explosions, shock physics, cosmic-ray acceleration, and interactions between supernova ejecta and the interstellar medium.

Existing catalogues, including Green's Galactic SNR Catalogue and SNRcat, provide valuable information about known Galactic SNRs. However, observational properties and classifications of SNR candidates are distributed across many publications and surveys.

snrcancat aims to establish a literature-based, searchable, extensible database of Galactic supernova remnants and SNR candidates.

The project will integrate source identification, classification history, observational properties, multi-wavelength evidence, and bibliographic references into a unified scientific data model.

## 1.2 Project Objectives

The primary objectives are:

1. Establish a structured catalogue of Galactic SNRs and candidates.
2. Preserve source classifications reported by different publications.
3. Record physical measurements with explicit bibliographic provenance.
4. Support radio continuum, spectral, polarization, and multi-wavelength observational information.
5. Provide a searchable and filterable web interface.
6. Integrate Aladin Lite for interactive astronomical sky visualization.
7. Allow scientific contributions through GitHub Pull Requests.
8. Maintain a reproducible, version-controlled scientific dataset.
9. Support future expansion to extragalactic SNR populations.
10. Provide publicly accessible data downloads.

## 1.3 Intended Users

The primary users are:

- Researchers studying Galactic SNRs and PWNe.
- Radio astronomers using FAST, ASKAP, MeerKAT, LOFAR, ATCA, and related facilities.
- Researchers investigating multi-wavelength SNR emission.
- Observers selecting targets for follow-up observations.
- Students working on Galactic astronomy.

## 1.4 Scientific Principles

snrcancat must follow these principles:

**Scientific traceability**

Every published measurement or classification must be linked to its original reference.

**Preservation of historical classifications**

Conflicting classifications from different publications must be preserved rather than overwritten.

**Separation of evidence and interpretation**

An observational detection does not automatically establish that a source is an SNR.

**Data reproducibility**

The database must be reconstructable from version-controlled source files.

**Extensibility**

New parameters, telescopes, surveys, wavebands, and source populations should be supported without major architectural changes.

**Open development**

Changes to the database should be reviewed through GitHub Pull Requests.

---

# 2. Development Scope

## 2.1 Phase 1 — Minimum Viable Product

Phase 1 must deliver:

- A functional GitHub Pages website.
- A structured source catalogue.
- Source search by name and alias.
- Filtering by identification status and morphology.
- Sorting by source name, Galactic longitude, and angular size.
- Source detail pages.
- Bibliographic reference links.
- Measurement and classification history tables.
- Aladin Lite sky visualization.
- CSV and JSON data exports.
- Python-based data validation.
- GitHub Actions testing and deployment.
- A documented contribution workflow.

The initial catalogue should contain 5–20 verified test sources.

## 2.2 Explicitly Excluded from Phase 1

Do not implement:

- User registration.
- Online database editing.
- User-submitted web forms.
- Authentication systems.
- PostgreSQL or remote database services.
- FastAPI backend.
- Automatic ADS literature harvesting.
- FITS file hosting.
- Automated scientific classification.
- Machine-learning classification.
- Complex multi-wavelength image processing.
- Full VO TAP or ADQL services.
- Automatic ingestion of every published SNR catalogue.

These features may be considered in future phases.

---

# 3. Technical Architecture

## 3.1 Architecture

Use a static website architecture.

Scientific source files are stored in CSV format. Python scripts validate the data and generate JSON files for the website.

The frontend loads the generated JSON and implements client-side searching, filtering, sorting, and source detail rendering.

GitHub Actions performs validation and deployment.

## 3.2 Technology Stack

| Component | Technology |
|---|---|
| Scientific data | CSV |
| Data schema | YAML |
| Data processing | Python 3.11+ |
| Astronomy utilities | Astropy |
| Dataframes | Pandas |
| Validation | Python, pytest |
| Frontend | HTML, CSS, JavaScript |
| Catalogue table | Tabulator |
| Sky viewer | Aladin Lite |
| Hosting | GitHub Pages |
| Version control | Git |
| CI/CD | GitHub Actions |

Prefer a lightweight implementation without a large frontend framework.

Use pinned or bounded dependency versions and document their compatibility.

## 3.3 Deployment Requirements

The website must work under both:

- A GitHub Pages project path such as `https://whjing.github.io/snrcancat/`.
- A future custom domain.

Avoid hard-coded absolute asset paths.

Use relative URLs or a configurable base path.

The website must not require a Python runtime on the hosting server.

---

# 4. Repository Structure

Create the following structure:

```text
snrcancat/
├── README.md
├── LICENSE
├── CITATION.cff
├── CONTRIBUTING.md
├── CHANGELOG.md
├── pyproject.toml
├── .gitignore
│
├── data/
│   ├── raw/
│   │   └── README.md
│   ├── catalog/
│   │   ├── sources.csv
│   │   ├── aliases.csv
│   │   ├── classifications.csv
│   │   ├── measurements.csv
│   │   ├── evidence.csv
│   │   ├── observations.csv
│   │   └── references.csv
│   └── schema/
│       └── fields.yaml
│
├── scripts/
│   ├── validate.py
│   ├── build.py
│   └── import_green.py
│
├── website/
│   ├── index.html
│   ├── catalog.html
│   ├── source.html
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   ├── app.js
│   │   ├── catalog.js
│   │   ├── source.js
│   │   └── aladin.js
│   └── data/
│
├── tests/
│   ├── fixtures/
│   ├── test_schema.py
│   ├── test_coordinates.py
│   ├── test_references.py
│   └── test_build.py
│
├── docs/
│   ├── PROJECT.md
│   ├── DATA_MODEL.md
│   ├── DATA_POLICY.md
│   ├── ROADMAP.md
│   └── DEVELOPMENT.md
│
└── .github/
    ├── workflows/
    │   ├── validate.yml
    │   └── deploy.yml
    └── PULL_REQUEST_TEMPLATE.md
```

Generated files under `website/data/` must not be manually edited.

---

# 5. Scientific Data Model

## 5.1 General Requirements

Use seven logically related tables.

All primary keys must be stable string identifiers.

Foreign-key relationships must be validated.

Empty values must be represented consistently.

Never use source names as database primary keys.

Scientific measurements and source classifications must retain bibliographic provenance.

## 5.2 Sources Table

File: `data/catalog/sources.csv`

Required columns:

| Column | Type | Description |
|---|---|---|
| source_id | string | Stable internal source identifier |
| primary_name | string | Preferred display name |
| host_galaxy | string | Host galaxy |
| ra_deg | float | ICRS right ascension |
| dec_deg | float | ICRS declination |
| glon_deg | float | Galactic longitude |
| glat_deg | float | Galactic latitude |
| major_arcmin | float/null | Major angular diameter |
| minor_arcmin | float/null | Minor angular diameter |
| position_ref_id | string | Reference for adopted position |
| size_ref_id | string/null | Reference for angular size |

Constraints:

- `source_id` must be unique.
- `primary_name` must not be empty.
- `ra_deg` must be in [0, 360).
- `dec_deg` must be in [-90, 90].
- `glon_deg` must be in [0, 360).
- `glat_deg` must be in [-90, 90].
- Angular diameters must be positive when present.
- `major_arcmin >= minor_arcmin` when both exist.
- Coordinates must be consistent within a documented tolerance.
- Reference IDs must exist in the references table.

Use Astropy for coordinate transformations and consistency checks.

The default host galaxy is `Milky Way`, but the schema must not hard-code this restriction.

## 5.3 Aliases Table

File: `aliases.csv`

Columns:

- `source_id`
- `alias`
- `reference_id`

Requirements:

- Support multiple aliases per source.
- Search must include aliases.
- Duplicate aliases for the same source must be detected.
- Ambiguous aliases shared by multiple sources must be flagged for manual review rather than silently merged.
- Preserve original catalogue designations.

## 5.4 Classifications Table

File: `classifications.csv`

Columns:

- `classification_id`
- `source_id`
- `status`
- `morphology`
- `original_classification`
- `reference_id`
- `classification_date`
- `notes`

Allowed normalized status values:

- `confirmed`
- `probable`
- `possible`
- `disputed`
- `rejected`
- `unknown`

Allowed morphology values:

- `shell`
- `filled_center`
- `composite`
- `unknown`

The classification table must preserve multiple records for the same source.

Do not overwrite historical classifications.

The website must distinguish between:

1. Classification reported by a publication.
2. Current snrcancat adopted classification.

For Phase 1, the adopted classification must be selected explicitly through a documented configuration or curated mapping.

Do not automatically assume that the newest publication is scientifically authoritative.

`classification_date` must not be fabricated from the publication year. It may be empty if no precise classification date is known.

## 5.5 Measurements Table

File: `measurements.csv`

Columns:

- `measurement_id`
- `source_id`
- `quantity`
- `value`
- `error_low`
- `error_high`
- `unit`
- `component`
- `frequency_min_mhz`
- `frequency_max_mhz`
- `limit_type`
- `method`
- `observation_id`
- `reference_id`
- `notes`

Initial supported quantities:

- `flux_density`
- `spectral_index`
- `rotation_measure`
- `distance`
- `age`
- `polarization_fraction`
- `angular_size`

Use a long-format table.

Each measurement must be a separate record.

Allow multiple measurements of the same quantity for the same source.

Do not overwrite older published measurements.

`component` may contain:

- `whole`
- `shell`
- `pwn`
- `filament`
- `other`

The scientific component vocabulary must be extensible.

For spectral indices, document the convention:

`S_nu ∝ nu^alpha`

Do not assume that all source publications use the same convention. Convert values only when the original convention is known and preserve the original information.

For flux densities, require an observing frequency or frequency range.

For upper limits, use `limit_type` rather than treating the limit as an ordinary detection.

The validator must reject invalid units and missing references.

## 5.6 Evidence Table

File: `evidence.csv`

Columns:

- `evidence_id`
- `source_id`
- `waveband`
- `evidence_type`
- `result`
- `reference_id`
- `observation_id`
- `notes`

Supported wavebands:

- `radio`
- `infrared`
- `optical`
- `ultraviolet`
- `xray`
- `gamma`

Supported evidence types include:

- `shell_morphology`
- `nonthermal_spectrum`
- `polarization`
- `depolarization`
- `optical_filaments`
- `shock_emission`
- `xray_counterpart`
- `gamma_counterpart`

Allowed result values:

- `detected`
- `not_detected`
- `inconclusive`
- `not_assessed`

Missing evidence records must not be interpreted as non-detections.

Evidence should represent reported observational results, not automatic scientific confirmation.

## 5.7 Observations Table

File: `observations.csv`

Columns:

- `observation_id`
- `source_id`
- `telescope`
- `instrument`
- `survey`
- `frequency_mhz`
- `resolution_arcsec`
- `reference_id`
- `data_url`
- `notes`

Allow unknown frequency and resolution when scientifically appropriate.

External data URLs must be validated for basic URL syntax.

Do not download or redistribute FITS files automatically.

The Phase 1 observation model is intentionally simplified. Future versions may separate observing datasets from source-observation relationships.

## 5.8 References Table

File: `references.csv`

Columns:

- `reference_id`
- `bibcode`
- `doi`
- `arxiv_id`
- `title`
- `authors`
- `year`
- `url`

Requirements:

- Every published measurement must have a valid `reference_id`.
- Every reference must contain at least one resolvable bibliographic identifier or a documented source URL.
- DOI values must be normalized.
- ADS Bibcodes must be stored without an ADS URL prefix.
- Bibliographic metadata must not be invented.
- Duplicate references should be detected by DOI or Bibcode.
- References must support multiple associated sources and measurements.

Construct external links safely.

For ADS:

`https://ui.adsabs.harvard.edu/abs/{bibcode}/abstract`

For DOI:

`https://doi.org/{doi}`

Use URL encoding where necessary.

---

# 6. Data Validation

Implement `scripts/validate.py`.

Validation must check:

1. Required columns exist.
2. Required values are not missing.
3. Primary keys are unique.
4. Foreign keys reference existing records.
5. Coordinate ranges are valid.
6. ICRS and Galactic coordinates are consistent.
7. Angular sizes are physically valid.
8. Measurement units are supported.
9. Classification and evidence values follow the schema.
10. Bibliographic identifiers have valid basic formats.
11. Measurement references exist.
12. Duplicate source aliases are detected.
13. Invalid numeric values such as NaN and infinity are rejected where inappropriate.
14. CSV files use UTF-8 encoding.
15. Unexpected columns are reported.

Provide informative errors identifying the file, row, field, and problem.

The validator must return a nonzero exit status on validation failure.

Warnings and errors must be distinguished.

Do not print decorative separator lines.

---

# 7. Data Build Pipeline

Implement `scripts/build.py`.

The build script must:

1. Run validation before generating website data.
2. Read the source CSV tables.
3. Resolve relationships between sources, aliases, classifications, measurements, evidence, observations, and references.
4. Generate a compact catalogue JSON file.
5. Generate source-detail JSON data.
6. Generate downloadable CSV files.
7. Generate metadata describing the database version and build date.
8. Write outputs to `website/data/`.

Suggested output structure:

```text
website/data/
├── catalog.json
├── sources/
│   ├── SNR000001.json
│   └── SNR000002.json
├── downloads/
│   └── catalog.csv
└── metadata.json
```

The build must be deterministic for identical inputs, except for explicitly documented build metadata.

Generated JSON must not contain NaN or Infinity.

Avoid unnecessary duplication of bibliographic data where practical.

---

# 8. Website Design

## 8.1 Design Principles

The website should resemble a professional scientific database.

Use:

- Clean typography.
- Light background by default.
- Responsive layouts.
- Clear scientific metadata.
- Accessible contrast.
- Consistent units.
- Minimal visual decoration.
- English interface.

Avoid excessive animation, decorative graphics, and unnecessary UI complexity.

The website must be usable on desktop and mobile devices.

## 8.2 Home Page

File: `website/index.html`

The homepage should include:

- Project title.
- Short scientific description.
- Catalogue search field.
- Number of sources.
- Number of candidates.
- Database version.
- Link to full catalogue.
- Link to documentation.
- Link to GitHub repository.
- Data citation information.

All counts must be calculated from generated data.

Do not hard-code source statistics.

## 8.3 Catalogue Page

File: `website/catalog.html`

Implement a searchable and sortable source table.

Required columns:

- Source name.
- Identification status.
- Morphology.
- Galactic longitude.
- Galactic latitude.
- Angular size.

Required functions:

- Search by primary name.
- Search by aliases.
- Filter by identification status.
- Filter by morphology.
- Sort by source name.
- Sort by Galactic longitude.
- Sort by angular size.
- Reset filters.
- Show matching source count.
- Export the filtered catalogue as CSV.
- Click a source to open its detail page.

Search should be case-insensitive.

Handle names containing plus signs, minus signs, Unicode minus signs, and spaces.

Use appropriate escaping to avoid HTML injection from catalogue strings.

## 8.4 Source Detail Page

File: `website/source.html`

Use a query parameter such as:

`source.html?id=SNR000001`

The detail page must contain:

### General Information

- Primary name.
- Aliases.
- Host galaxy.
- Coordinates.
- Angular dimensions.
- Adopted classification.
- Morphological type.

### Classification History

Display classification records with:

- Status.
- Morphology.
- Original classification.
- Publication.
- Date when available.
- Notes.

### Physical Measurements

Display:

- Quantity.
- Value.
- Uncertainty.
- Unit.
- Component.
- Frequency information.
- Reference.

Do not combine incompatible measurements into a single adopted value without an explicit selection policy.

### Multi-wavelength Evidence

Display available evidence grouped by waveband.

Distinguish between detection, non-detection, inconclusive results, and unassessed evidence.

### Observations

Display telescope, instrument, survey, observing frequency, angular resolution, and data links.

### References

Provide clickable ADS, DOI, or arXiv links.

### Sky Viewer

Embed Aladin Lite centered on the source position.

---

# 9. Aladin Lite Integration

Use the maintained Aladin Lite JavaScript API.

Requirements:

1. Display an interactive sky viewer on the source detail page.
2. Center the viewer on the source ICRS coordinates.
3. Use an appropriate initial field of view.
4. Mark the source position.
5. Display a source label.
6. Support standard pan and zoom interactions.
7. Provide a fallback message when the viewer cannot load.
8. Avoid requiring user credentials.

Use the angular dimensions to estimate the initial field of view, with reasonable minimum and maximum bounds.

For extended sources, the viewer should show the entire approximate source region.

Do not draw a circular boundary for an elliptical source unless clearly identified as an approximation.

If source geometry is unavailable, display a position marker only.

Document the external sky survey services used by the viewer.

Do not imply that all Aladin Lite backgrounds are available for every sky position or wavelength.

---

# 10. Bibliographic Provenance

Bibliographic provenance is a core scientific requirement.

Every classification, measurement, and evidence record must link to a reference.

The website must allow users to identify the original publication supporting a displayed value.

Do not present inferred or manually calculated values as published measurements.

If derived values are added in the future, record:

- Derivation method.
- Input measurements.
- Software or calculation version.
- Original references.
- Responsible contributor.

Do not automatically replace measurements when newer publications appear.

---

# 11. GitHub Collaboration

## 11.1 Contribution Workflow

Contributors should:

1. Fork the repository or create a feature branch.
2. Modify the appropriate CSV files.
3. Add bibliographic references.
4. Run local validation.
5. Submit a Pull Request.
6. Describe the scientific reason for the change.
7. Wait for review before merging.

## 11.2 Pull Request Template

The template should request:

- Type of contribution.
- Sources added or modified.
- References added.
- Measurements modified.
- Classification changes.
- Scientific justification.
- Validation status.

## 11.3 Review Requirements

Separate:

**Technical validation**

- CSV structure.
- IDs.
- Coordinates.
- Units.
- Foreign keys.
- Schema compliance.

**Scientific review**

- Correct interpretation of references.
- Correct transcription of measurements.
- Classification justification.
- Evidence interpretation.

Automated tests cannot replace scientific review.

---

# 12. Continuous Integration and Deployment

## 12.1 Validation Workflow

Create `.github/workflows/validate.yml`.

Trigger on:

- Pull Requests.
- Pushes to the main branch.

Steps:

1. Check out the repository.
2. Set up Python.
3. Install dependencies.
4. Run data validation.
5. Run pytest.
6. Build website data.
7. Verify expected output files.

Fail the workflow if validation or tests fail.

## 12.2 Deployment Workflow

Create `.github/workflows/deploy.yml`.

Trigger on successful changes to the main branch.

Steps:

1. Check out the repository.
2. Install Python dependencies.
3. Validate the catalogue.
4. Build website JSON.
5. Upload the static website artifact.
6. Deploy to GitHub Pages.

Use official GitHub Pages deployment actions and least-privilege permissions.

Do not store access tokens or credentials in the repository.

## 12.3 Deployment Compatibility

The generated website must work at a GitHub Pages project URL.

Test all relative paths.

Do not assume deployment at the domain root.

---

# 13. Testing Requirements

Implement pytest tests for:

- Duplicate source IDs.
- Missing required fields.
- Invalid coordinates.
- Inconsistent coordinate systems.
- Invalid angular sizes.
- Missing reference IDs.
- Duplicate bibliographic references.
- Invalid classification values.
- Invalid measurement units.
- Missing frequency information for flux densities.
- Valid upper-limit measurements.
- Empty optional values.
- Successful JSON generation.
- Correct relationship resolution.
- Stable source-detail URLs.

Create test fixtures containing valid and invalid records.

Tests must not depend on external network services.

Frontend functionality should also be tested manually or with lightweight automated browser tests when practical.

---

# 14. Initial Test Dataset

Use a small set of representative sources to test the database structure.

Suggested scientific targets:

- G310.6−1.6
- G309.8−2.6
- G159.6+7.3
- G182.5−4.0
- One additional well-documented shell-type SNR

Important:

These are suggested targets, not permission to invent their measurements or classifications.

Only populate values that can be verified from supplied source material or authoritative references.

For development, create separate synthetic fixtures containing explicitly fictional data.

Do not publish synthetic fixture data as real astronomical measurements.

The production catalogue may initially contain fewer than five sources if sufficient verified information is unavailable.

---

# 15. Documentation

## README.md

Include:

- Project description.
- Scientific motivation.
- Main features.
- Installation instructions.
- Local development instructions.
- Data validation commands.
- Website build commands.
- Deployment instructions.
- Citation instructions.
- Contribution guidelines.

## DATA_MODEL.md

Document:

- All tables.
- All fields.
- Units.
- Controlled vocabularies.
- Null-value policies.
- Relationships.
- Scientific interpretation.
- Examples.

## DATA_POLICY.md

Document:

- Source attribution.
- Data provenance.
- Classification policy.
- Corrections.
- Versioning.
- Third-party data redistribution.
- Scientific review.

## DEVELOPMENT.md

Document:

- Environment setup.
- Local web server.
- Python dependencies.
- Testing.
- Build commands.
- GitHub Pages deployment.

## ROADMAP.md

Describe future milestones.

---

# 16. Licensing and Attribution

Do not automatically assign a redistribution license to imported third-party catalogue data.

Separate:

1. Source code license.
2. Original snrcancat metadata license.
3. Third-party catalogue licenses and attribution requirements.

If licensing information is unavailable, record the uncertainty and do not redistribute restricted datasets.

Do not fabricate bibliographic references or licensing permissions.

`CITATION.cff` may initially identify the software project, but must not claim an unpublished paper or DOI.

---

# 17. Development Milestones

## Milestone 1 — Repository Initialization

Deliver:

- Repository structure.
- README.
- Python project configuration.
- Initial documentation.
- Empty CSV schemas.
- Test infrastructure.

Acceptance criteria:

- Dependencies install successfully.
- Tests can be executed.
- CSV schemas are documented.
- No scientific values are fabricated.

## Milestone 2 — Data Validation

Deliver:

- CSV loading.
- Schema validation.
- Coordinate validation.
- Reference validation.
- Test fixtures.

Acceptance criteria:

- Valid fixtures pass.
- Invalid fixtures fail with informative errors.
- Foreign keys are checked.
- Coordinate consistency is tested.

## Milestone 3 — Data Build Pipeline

Deliver:

- CSV-to-JSON conversion.
- Catalogue JSON.
- Source-detail JSON.
- CSV export.
- Metadata generation.

Acceptance criteria:

- Generated JSON is valid.
- Source relationships are correct.
- Repeated builds are deterministic.
- No manual editing of generated files is required.

## Milestone 4 — Catalogue Website

Deliver:

- Homepage.
- Searchable catalogue.
- Filtering.
- Sorting.
- Source links.
- CSV export.

Acceptance criteria:

- Search works with primary names and aliases.
- Filters can be combined.
- Sorting works correctly.
- Invalid source links are handled.
- Website works under a GitHub Pages subpath.

## Milestone 5 — Source Detail and Sky Viewer

Deliver:

- Source detail page.
- Classification history.
- Measurement tables.
- Evidence tables.
- Bibliographic links.
- Aladin Lite integration.

Acceptance criteria:

- Each source has a stable detail URL.
- Scientific values display units and references.
- Aladin Lite centers on the correct coordinates.
- Missing data are handled gracefully.

## Milestone 6 — Deployment and Collaboration

Deliver:

- GitHub Actions validation.
- GitHub Pages deployment.
- Pull Request template.
- Contribution guidelines.
- Final documentation.

Acceptance criteria:

- Pull Requests trigger validation.
- Invalid data cannot pass CI.
- Main branch builds successfully.
- Website is publicly accessible after repository Pages configuration.
- A new contributor can follow documented instructions.

---

# 18. Future Development

Potential Phase 2 features:

- Full Green Catalogue ingestion.
- Additional published candidate catalogues.
- Advanced spatial search.
- Galactic-coordinate sky map.
- Survey coverage visualization.
- Multi-wavelength image overlays.
- More detailed polarization and Faraday rotation measurements.
- Improved source component modeling.
- ADS-assisted bibliography ingestion.
- Automated catalogue cross-matching.
- Database release DOI.

Potential Phase 3 features:

- PostgreSQL backend.
- REST API.
- VO-compatible data access.
- Advanced astronomical queries.
- Community curation interfaces.
- Data release publications.

Do not implement Phase 2 or Phase 3 features without explicit approval.

---

# 19. Instructions for Codex

You are implementing snrcancat, a scientific astronomical database and static website.

Follow the specification in this document.

## General Rules

1. Prioritize scientific data correctness over visual complexity.
2. Keep the implementation lightweight and maintainable.
3. Use Python for data processing and validation.
4. Use plain HTML, CSS, and JavaScript for the initial website.
5. Do not introduce a backend server.
6. Do not fabricate astronomical measurements or bibliographic references.
7. Do not silently overwrite historical classifications.
8. Use stable internal identifiers.
9. Keep scientific source data separate from generated website files.
10. Write clear, maintainable code with appropriate tests.
11. Do not add unnecessary decorative logging.
12. Do not perform unrelated repository modifications.
13. Do not introduce paid services.
14. Document all important architectural decisions.
15. Stop and ask for clarification when a scientific interpretation cannot be determined reliably.

## Implementation Strategy

Implement one milestone at a time.

Before each milestone:

- Inspect the existing repository.
- Identify relevant files.
- Describe the planned changes briefly.

After each milestone:

- Run the relevant tests.
- Fix failures.
- Summarize files created or modified.
- Report any unresolved issues.
- Provide instructions for testing the result.
- Stop and wait for approval before starting the next milestone.

Do not implement the entire project in one uncontrolled pass.

## Initial Task

Start with **Milestone 1 — Repository Initialization** only.

Create the project structure, documentation skeleton, CSV schemas, Python configuration, and test infrastructure.

Do not populate unverified scientific data.

Do not implement the website yet.

After completing Milestone 1, report:

- Repository structure.
- Files created.
- Dependencies.
- Test results.
- Design decisions requiring approval.
- Recommended next steps.

Wait for explicit approval before proceeding to Milestone 2.

---

# 20. Definition of Done

Phase 1 is complete when:

- The scientific data model is documented.
- CSV source files pass validation.
- Every published measurement is linked to a reference.
- Classification history is preserved.
- The build pipeline generates valid website data.
- Users can search, filter, and sort sources.
- Users can inspect individual source details.
- Aladin Lite displays source positions.
- Users can download catalogue data.
- GitHub Actions validates Pull Requests.
- The website can be deployed to GitHub Pages.
- Documentation is sufficient for independent contributors.
- No unverified scientific data are presented as established facts.

**The primary deliverable is a reproducible scientific database with a usable web interface, not merely a visually attractive website.**