function fieldOfView(source) {
  const major = Number(source.major_arcmin);
  if (!Number.isFinite(major) || major <= 0) return 0.5;
  return Math.min(8, Math.max(0.15, (major / 60) * 3));
}

export function initializeAladin(source) {
  const fallback = document.getElementById("aladin-fallback");
  const viewer = document.getElementById("aladin");
  const ra = Number(source.ra_deg);
  const dec = Number(source.dec_deg);
  if (!Number.isFinite(ra) || !Number.isFinite(dec) || !window.A) {
    fallback.hidden = false;
    viewer.hidden = true;
    return;
  }
  try {
    const aladin = window.A.aladin("#aladin", {
      survey: "P/DSS2/color",
      target: `${ra} ${dec}`,
      fov: fieldOfView(source),
      showReticle: true,
      showFullscreenControl: true,
      showLayersControl: true,
    });
    const catalogue = window.A.catalog({ name: "snrcancat position", sourceSize: 14, color: "#e26d25" });
    catalogue.addSources([window.A.source(ra, dec, { name: source.primary_name })]);
    aladin.addCatalog(catalogue);
  } catch (error) {
    fallback.hidden = false;
    viewer.hidden = true;
    console.error(error);
  }
}
