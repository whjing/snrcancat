async function loadJson(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`Unable to load ${path}`);
  return response.json();
}

function setText(id, value) {
  const element = document.getElementById(id);
  if (element) element.textContent = value;
}

try {
  const [catalogue, metadata] = await Promise.all([loadJson("data/catalog.json"), loadJson("data/metadata.json")]);
  setText("source-count", String(catalogue.sources.length));
  setText("candidate-count", String(metadata.candidate_count));
  setText("database-version", `v${metadata.database_version}`);
} catch (error) {
  setText("source-count", "Unavailable");
  setText("candidate-count", "Unavailable");
  setText("database-version", "Unavailable");
  console.error(error);
}
