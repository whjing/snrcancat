const state = { sources: [], sortKey: "primary_name", ascending: true };
const statusFilter = document.getElementById("status-filter");
const morphologyFilter = document.getElementById("morphology-filter");
const searchInput = document.getElementById("catalogue-search");
const body = document.getElementById("catalogue-body");
const summary = document.getElementById("catalogue-summary");
const errorMessage = document.getElementById("catalogue-error");

function normalize(value) {
  return String(value ?? "")
    .normalize("NFKC")
    .replace(/[−–—]/g, "-")
    .replace(/\s*([+-])\s*/g, "$1")
    .replace(/\s+/g, " ")
    .trim()
    .toLocaleLowerCase();
}

function display(value, fallback = "—") {
  return value === null || value === undefined || value === "" ? fallback : String(value);
}

function sizeLabel(source) {
  if (source.major_arcmin === null || source.major_arcmin === undefined) return "—";
  return source.minor_arcmin === null || source.minor_arcmin === undefined
    ? `${source.major_arcmin}′`
    : `${source.major_arcmin}′ × ${source.minor_arcmin}′`;
}

function addOptions(select, values) {
  [...values].filter(Boolean).sort().forEach((value) => {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = value.replaceAll("_", " ");
    select.append(option);
  });
}

function filteredSources() {
  const query = normalize(searchInput.value);
  const status = statusFilter.value;
  const morphology = morphologyFilter.value;
  return state.sources
    .filter((source) => {
      const searchable = [source.primary_name, ...(source.aliases || [])].map(normalize).join(" ");
      return (!query || searchable.includes(query))
        && (!status || source.adopted_status === status)
        && (!morphology || source.adopted_morphology === morphology);
    })
    .sort((left, right) => {
      const leftValue = left[state.sortKey];
      const rightValue = right[state.sortKey];
      const missing = (value) => value === null || value === undefined || value === "";
      if (missing(leftValue) || missing(rightValue)) return missing(leftValue) === missing(rightValue) ? 0 : missing(leftValue) ? 1 : -1;
      const comparison = typeof leftValue === "number" && typeof rightValue === "number"
        ? leftValue - rightValue
        : String(leftValue).localeCompare(String(rightValue), undefined, { sensitivity: "base" });
      return state.ascending ? comparison : -comparison;
    });
}

function addCell(row, text) {
  const cell = document.createElement("td");
  cell.textContent = text;
  row.append(cell);
}

function render() {
  const sources = filteredSources();
  body.replaceChildren();
  if (!sources.length) {
    const row = document.createElement("tr");
    const cell = document.createElement("td");
    cell.className = "empty-row";
    cell.colSpan = 6;
    cell.textContent = state.sources.length ? "No sources match the selected filters." : "No catalogue sources have been published yet.";
    row.append(cell);
    body.append(row);
  } else {
    for (const source of sources) {
      const row = document.createElement("tr");
      const name = document.createElement("td");
      const link = document.createElement("a");
      link.href = `source.html?id=${encodeURIComponent(source.source_id)}`;
      link.textContent = source.primary_name;
      name.append(link);
      row.append(name);
      addCell(row, display(source.adopted_status)?.replaceAll("_", " "));
      addCell(row, display(source.adopted_morphology)?.replaceAll("_", " "));
      addCell(row, source.glon_deg === null ? "—" : `${source.glon_deg}°`);
      addCell(row, source.glat_deg === null ? "—" : `${source.glat_deg}°`);
      addCell(row, sizeLabel(source));
      body.append(row);
    }
  }
  summary.textContent = `${sources.length} of ${state.sources.length} source${state.sources.length === 1 ? "" : "s"} shown`;
}

function csvValue(value) {
  const text = value === null || value === undefined ? "" : String(value);
  return /[",\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
}

function exportFilteredCsv() {
  const headers = ["source_id", "primary_name", "aliases", "host_galaxy", "ra_deg", "dec_deg", "glon_deg", "glat_deg", "major_arcmin", "minor_arcmin", "adopted_status", "adopted_morphology"];
  const lines = [headers.join(",")];
  for (const source of filteredSources()) {
    const row = { ...source, aliases: (source.aliases || []).join(" | ") };
    lines.push(headers.map((header) => csvValue(row[header])).join(","));
  }
  const blob = new Blob([`${lines.join("\n")}\n`], { type: "text/csv;charset=utf-8" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = "snrcancat-filtered-catalogue.csv";
  link.click();
  URL.revokeObjectURL(link.href);
}

function loadQuery() {
  const query = new URLSearchParams(window.location.search).get("q");
  if (query) searchInput.value = query;
}

async function initialize() {
  try {
    const response = await fetch("data/catalog.json");
    if (!response.ok) throw new Error(`Unable to load data/catalog.json (${response.status})`);
    const catalogue = await response.json();
    state.sources = catalogue.sources || [];
    addOptions(statusFilter, new Set(state.sources.map((source) => source.adopted_status)));
    addOptions(morphologyFilter, new Set(state.sources.map((source) => source.adopted_morphology)));
    loadQuery();
    render();
  } catch (error) {
    errorMessage.hidden = false;
    errorMessage.textContent = "The catalogue data could not be loaded. Please rebuild the website data and try again.";
    summary.textContent = "Catalogue unavailable";
    console.error(error);
  }
}

[searchInput, statusFilter, morphologyFilter].forEach((element) => element.addEventListener("input", render));
document.getElementById("reset-filters").addEventListener("click", () => { searchInput.value = ""; statusFilter.value = ""; morphologyFilter.value = ""; render(); });
document.getElementById("export-csv").addEventListener("click", exportFilteredCsv);
document.querySelectorAll(".sort-button").forEach((button) => button.addEventListener("click", () => { const key = button.dataset.sort; state.ascending = state.sortKey === key ? !state.ascending : true; state.sortKey = key; render(); }));
initialize();
