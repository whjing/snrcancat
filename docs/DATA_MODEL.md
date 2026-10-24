# Data model

The canonical machine-readable schema is
[`data/schema/fields.yaml`](../data/schema/fields.yaml). The production tables
are header-only until verified records can be curated.

| Table | Purpose | Primary key |
| --- | --- | --- |
| `sources` | Stable source identity and adopted position/size | `source_id` |
| `aliases` | Published or catalogue designations | `(source_id, alias)` |
| `classifications` | Publication-specific classification history | `classification_id` |
| `measurements` | Long-format physical measurements | `measurement_id` |
| `evidence` | Reported multi-wavelength observational results | `evidence_id` |
| `observations` | Simplified source-observation metadata | `observation_id` |
| `references` | Bibliographic identity and optional metadata | `reference_id` |

Foreign keys use stable IDs, never source names. Empty CSV fields represent
null only for optional fields. The validator rejects NaN and infinite numeric
values, resolves foreign keys, and checks ICRS/Galactic-coordinate consistency
with Astropy to 1 arcsecond. This tolerance is configured in
`fields.yaml` rather than inferred from a source record.

`measurements` uses `S_nu ∝ nu^alpha` for the normalized spectral-index
convention. The original convention must be retained in notes whenever a
conversion is justified. Missing evidence is not a non-detection.

Initial supported measurement units are: flux density (`Jy`, `mJy`, `uJy`),
spectral index (`1`), rotation measure (`rad m-2`), distance (`pc`, `kpc`),
age (`yr`, `kyr`), polarization fraction (`1`, `%`), and angular size
(`arcmin`, `arcsec`, `deg`). Unit expansion requires a documented validator
and schema change.

The production model has no synthetic examples. Test-only fixtures added in a
later validation milestone must be explicitly fictional.

## Adopted classifications

`data/schema/adopted_classifications.yaml` maps a `source_id` to an explicit
`classification_id`. The build never assumes that the newest classification is
adopted. A source with no mapping has null adopted-status and morphology fields
in the compact catalogue while retaining its complete reported history in the
source-detail JSON.

