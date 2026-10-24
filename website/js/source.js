import { initializeAladin } from "./aladin.js";

const empty = "—";

function display(value, fallback = empty) {
  return value === null || value === undefined || value === "" ? fallback : String(value);
}

function titleCase(value) {
  return display(value).replaceAll("_", " ");
}

function safeUrl(value) {
  try {
    const url = new URL(value);
    return ["http:", "https:"].includes(url.protocol) ? url.href : null;
  } catch {
    return null;
  }
}

function addTextCell(row, value) {
  const cell = document.createElement("td");
  cell.textContent = value;
  row.append(cell);
}

function referenceUrl(reference) {
  if (reference.bibcode) return `https://ui.adsabs.harvard.edu/abs/${encodeURIComponent(reference.bibcode)}/abstract`;
  if (reference.doi) return `https://doi.org/${reference.doi}`;
  if (reference.arxiv_id) return `https://arxiv.org/abs/${encodeURIComponent(reference.arxiv_id)}`;
  return safeUrl(reference.url);
}

function referenceLink(referenceId, references) {
  const reference = references.get(referenceId);
  if (!reference) return document.createTextNode(display(referenceId));
  const link = document.createElement("a");
  link.textContent = reference.authors || reference.title || reference.reference_id;
  const url = referenceUrl(reference);
  link.href = url || "#references";
  if (url) { link.target = "_blank"; link.rel = "noopener noreferrer"; }
  return link;
}

function renderGeneral(source) {
  const fields = [
    ["Host galaxy", source.host_galaxy],
    ["ICRS coordinates", `${display(source.ra_deg)}°, ${display(source.dec_deg)}°`],
    ["Galactic coordinates", `${display(source.glon_deg)}°, ${display(source.glat_deg)}°`],
    ["Angular dimensions", source.major_arcmin === null ? empty : `${source.major_arcmin}′${source.minor_arcmin === null ? "" : ` × ${source.minor_arcmin}′`}`],
  ];
  const list = document.getElementById("general-information");
  for (const [label, value] of fields) {
    const term = document.createElement("dt"); term.textContent = label;
    const definition = document.createElement("dd"); definition.textContent = value;
    list.append(term, definition);
  }
}

function renderAdopted(record, references) {
  const container = document.getElementById("adopted-classification");
  if (!record) { container.textContent = "No adopted classification has been selected."; return; }
  const text = document.createElement("p"); text.textContent = `${titleCase(record.status)} · ${titleCase(record.morphology)}`;
  const reference = document.createElement("p"); reference.append("Selected from: ", referenceLink(record.reference_id, references));
  container.append(text, reference);
}

function addEmptyRow(body, span, message) {
  const row = document.createElement("tr"); const cell = document.createElement("td");
  cell.className = "empty-row"; cell.colSpan = span; cell.textContent = message;
  row.append(cell); body.append(row);
}

function renderClassifications(records, references) {
  const body = document.getElementById("classifications-body");
  for (const record of records) {
    const row = document.createElement("tr");
    addTextCell(row, titleCase(record.status)); addTextCell(row, titleCase(record.morphology));
    addTextCell(row, display(record.original_classification));
    const publication = document.createElement("td"); publication.append(referenceLink(record.reference_id, references)); row.append(publication);
    addTextCell(row, display(record.classification_date)); addTextCell(row, display(record.notes)); body.append(row);
  }
  if (!records.length) addEmptyRow(body, 6, "No classification history has been published.");
}

function uncertainty(record) {
  const value = `${display(record.value)} ${display(record.unit, "")}`.trim();
  if (record.error_low === null && record.error_high === null) return `${record.limit_type ? `${titleCase(record.limit_type)}: ` : ""}${value}`;
  return `${record.limit_type ? `${titleCase(record.limit_type)}: ` : ""}${value} (−${record.error_low ?? "?"}, +${record.error_high ?? "?"})`;
}

function frequency(record) {
  if (record.frequency_min_mhz === null && record.frequency_max_mhz === null) return empty;
  if (record.frequency_min_mhz === null) return `≤ ${record.frequency_max_mhz} MHz`;
  if (record.frequency_max_mhz === null || record.frequency_max_mhz === record.frequency_min_mhz) return `${record.frequency_min_mhz} MHz`;
  return `${record.frequency_min_mhz}–${record.frequency_max_mhz} MHz`;
}

function renderMeasurements(records, references) {
  const body = document.getElementById("measurements-body");
  for (const record of records) {
    const row = document.createElement("tr");
    addTextCell(row, titleCase(record.quantity)); addTextCell(row, uncertainty(record));
    addTextCell(row, titleCase(record.component)); addTextCell(row, frequency(record)); addTextCell(row, display(record.method));
    const publication = document.createElement("td"); publication.append(referenceLink(record.reference_id, references)); row.append(publication); body.append(row);
  }
  if (!records.length) addEmptyRow(body, 6, "No physical measurements have been published.");
}

function renderEvidence(records, references) {
  const parent = document.getElementById("evidence-groups"); const grouped = new Map();
  for (const record of records) grouped.set(record.waveband, [...(grouped.get(record.waveband) || []), record]);
  if (!grouped.size) { parent.textContent = "No multi-wavelength evidence has been published."; return; }
  for (const [waveband, group] of grouped) {
    const section = document.createElement("section"); const heading = document.createElement("h3"); heading.textContent = titleCase(waveband);
    const list = document.createElement("ul");
    for (const record of group) {
      const item = document.createElement("li"); item.append(`${titleCase(record.evidence_type)}: ${titleCase(record.result)}. `, referenceLink(record.reference_id, references));
      if (record.notes) item.append(` — ${record.notes}`); list.append(item);
    }
    section.append(heading, list); parent.append(section);
  }
}

function renderObservations(records, references) {
  const body = document.getElementById("observations-body");
  for (const record of records) {
    const row = document.createElement("tr");
    addTextCell(row, record.telescope); addTextCell(row, [record.instrument, record.survey].filter(Boolean).join(" / ") || empty);
    addTextCell(row, record.frequency_mhz === null ? empty : `${record.frequency_mhz} MHz`); addTextCell(row, record.resolution_arcsec === null ? empty : `${record.resolution_arcsec}″`);
    const publication = document.createElement("td"); publication.append(referenceLink(record.reference_id, references)); row.append(publication);
    const data = document.createElement("td"); const url = safeUrl(record.data_url);
    if (url) { const link = document.createElement("a"); link.href = url; link.target = "_blank"; link.rel = "noopener noreferrer"; link.textContent = "Open data link"; data.append(link); } else data.textContent = empty;
    row.append(data); body.append(row);
  }
  if (!records.length) addEmptyRow(body, 6, "No observations have been published.");
}

function renderReferences(records) {
  const list = document.getElementById("references-list");
  for (const reference of records) {
    const item = document.createElement("li"); const label = [reference.authors, reference.year, reference.title].filter(Boolean).join(" · ") || reference.reference_id;
    const url = referenceUrl(reference);
    if (url) { const link = document.createElement("a"); link.href = url; link.target = "_blank"; link.rel = "noopener noreferrer"; link.textContent = label; item.append(link); } else item.textContent = label;
    list.append(item);
  }
  if (!records.length) list.textContent = "No references have been published.";
}

async function initialize() {
  const id = new URLSearchParams(window.location.search).get("id"); const error = document.getElementById("source-error");
  if (!id) { error.hidden = false; error.textContent = "A source identifier is required. Return to the catalogue and select a source."; return; }
  try {
    const response = await fetch(`data/sources/${encodeURIComponent(id)}.json`);
    if (!response.ok) throw new Error(`source response ${response.status}`);
    const detail = await response.json(); const references = new Map(detail.references.map((reference) => [reference.reference_id, reference]));
    document.title = `${detail.source.primary_name} — snrcancat`; document.getElementById("source-name").textContent = detail.source.primary_name;
    document.getElementById("source-aliases").textContent = detail.aliases.length ? `Also known as: ${detail.aliases.map((alias) => alias.alias).join(" · ")}` : "No published aliases.";
    renderGeneral(detail.source); renderAdopted(detail.adopted_classification, references); renderClassifications(detail.classifications, references);
    renderMeasurements(detail.measurements, references); renderEvidence(detail.evidence, references); renderObservations(detail.observations, references); renderReferences(detail.references);
    initializeAladin(detail.source); document.getElementById("source-content").hidden = false;
  } catch (exception) {
    error.hidden = false; error.textContent = "This source record could not be loaded. The identifier may be invalid or the website data may need rebuilding."; console.error(exception);
  }
}

initialize();
