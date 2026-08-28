// Loads benchmarks/results/results.json and renders the comparison.
// Falls back to an inlined snapshot so the page works when opened via file://
// (where fetch of a sibling file is often blocked). Serve the repo with
//   python3 -m http.server
// to always render the live results.

const FALLBACK = {
  token_backend: "estimate:regex-v1 (inlined fallback)",
  caveman: { files: 18, full_dump_tokens: 6914, compressed_tokens: 3673, token_reduction_pct: 46.9 },
  ponytail: {
    feature: "shipping cost calculator (weight + zone + loyalty)",
    over_engineered_loc: 151, minimal_loc: 24, loc_reduction_pct: 84.1,
    over_engineered_tokens: 2046, minimal_tokens: 417, token_reduction_pct: 79.6,
  },
};

function barRow(label, value, unit, cls, maxVal) {
  const pctWidth = Math.max(6, Math.round((value / maxVal) * 100));
  return `
    <div class="bar-row">
      <div class="bar-label"><span>${label}</span><span>${value.toLocaleString()} ${unit}</span></div>
      <div class="bar-track"><div class="bar-fill ${cls}" style="width:${pctWidth}%">${value.toLocaleString()}</div></div>
    </div>`;
}

function render(data) {
  document.getElementById("backend").textContent = "backend: " + data.token_backend;

  const cav = data.caveman;
  const cavMax = Math.max(cav.full_dump_tokens, cav.compressed_tokens);
  document.getElementById("caveman-bars").innerHTML =
    barRow("Full dump", cav.full_dump_tokens, "tok", "before", cavMax) +
    barRow("Caveman-compressed", cav.compressed_tokens, "tok", "after", cavMax);
  document.getElementById("caveman-headline").textContent =
    `−${cav.token_reduction_pct}% input tokens · ${cav.files} files`;

  const pony = data.ponytail;
  const ponyMax = Math.max(pony.over_engineered_loc, pony.minimal_loc);
  document.getElementById("ponytail-bars").innerHTML =
    barRow("Over-engineered", pony.over_engineered_loc, "LOC", "before", ponyMax) +
    barRow("Ponytail-minimal", pony.minimal_loc, "LOC", "after", ponyMax);
  document.getElementById("ponytail-headline").textContent =
    `−${pony.loc_reduction_pct}% LOC · −${pony.token_reduction_pct}% output tokens`;
  document.getElementById("ponytail-note").textContent =
    `${pony.feature} — behaviour verified identical across 36 input combinations.`;
}

fetch("../benchmarks/results/results.json")
  .then((r) => (r.ok ? r.json() : Promise.reject()))
  .then(render)
  .catch(() => render(FALLBACK));
