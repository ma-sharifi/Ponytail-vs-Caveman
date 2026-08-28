// Loads benchmarks/results/results.json and renders the comparison.
// Falls back to an inlined snapshot so the page works when opened via file://
// (where fetch of a sibling file is often blocked). Serve the repo with
//   python3 -m http.server
// to always render the live results.

const COLORS = {
  base: "#f97316",   // over-engineered / full dump
  pony: "#ec4899",   // ponytail
  karp: "#a855f7",   // karpathy
  good: "#22c55e",   // compressed / good
};

const FALLBACK = {
  token_backend: "estimate:regex-v1 (inlined fallback)",
  caveman: { files: 18, full_dump_tokens: 6914, compressed_tokens: 3673, token_reduction_pct: 46.9 },
  feature: {
    feature: "shipping cost calculator (weight + zone + loyalty)",
    variants: {
      over_engineered: { loc: 151, tokens: 2046 },
      ponytail: { loc: 24, tokens: 417, loc_reduction_pct: 84.1, token_reduction_pct: 79.6 },
      karpathy: { loc: 24, tokens: 678, loc_reduction_pct: 84.1, token_reduction_pct: 66.9 },
    },
  },
  footprint: { karpathy_skill_tokens_measured: 850 },
};

function barRow(label, value, unit, color, maxVal) {
  const w = Math.max(6, Math.round((value / maxVal) * 100));
  return `
    <div class="bar-row">
      <div class="bar-label"><span>${label}</span><span>${value.toLocaleString()} ${unit}</span></div>
      <div class="bar-track"><div class="bar-fill" style="width:${w}%;background:${color}">${value.toLocaleString()}</div></div>
    </div>`;
}

function render(data) {
  document.getElementById("backend").textContent = "backend: " + data.token_backend;

  // Caveman
  const cav = data.caveman;
  const cavMax = Math.max(cav.full_dump_tokens, cav.compressed_tokens);
  document.getElementById("caveman-bars").innerHTML =
    barRow("Full dump", cav.full_dump_tokens, "tok", COLORS.base, cavMax) +
    barRow("Caveman-compressed", cav.compressed_tokens, "tok", COLORS.good, cavMax);
  document.getElementById("caveman-headline").textContent =
    `-${cav.token_reduction_pct}% input tokens · ${cav.files} files`;

  // Feature (three-way)
  const v = data.feature.variants;
  const locMax = Math.max(v.over_engineered.loc, v.ponytail.loc, v.karpathy.loc);
  document.getElementById("loc-bars").innerHTML =
    barRow("Over-engineered", v.over_engineered.loc, "LOC", COLORS.base, locMax) +
    barRow("Ponytail-minimal", v.ponytail.loc, "LOC", COLORS.pony, locMax) +
    barRow("Karpathy", v.karpathy.loc, "LOC", COLORS.karp, locMax);
  document.getElementById("loc-headline").textContent =
    `Ponytail -${v.ponytail.loc_reduction_pct}% · Karpathy -${v.karpathy.loc_reduction_pct}% (same code)`;
  document.getElementById("feature-note").textContent =
    `${data.feature.feature} — all three verified identical across 36 input combinations.`;

  const tokMax = Math.max(v.over_engineered.tokens, v.ponytail.tokens, v.karpathy.tokens);
  document.getElementById("tok-bars").innerHTML =
    barRow("Over-engineered", v.over_engineered.tokens, "tok", COLORS.base, tokMax) +
    barRow("Ponytail-minimal", v.ponytail.tokens, "tok", COLORS.pony, tokMax) +
    barRow("Karpathy", v.karpathy.tokens, "tok", COLORS.karp, tokMax);
  document.getElementById("tok-headline").textContent =
    `Ponytail -${v.ponytail.token_reduction_pct}% · Karpathy -${v.karpathy.token_reduction_pct}% output tokens`;

  // Footprint (Karpathy measured; others documented ranges shown for context)
  const kp = data.footprint.karpathy_skill_tokens_measured;
  const fpMax = Math.max(kp, 1500);
  document.getElementById("footprint-bars").innerHTML =
    barRow("Karpathy skill (measured)", kp, "tok/turn", COLORS.karp, fpMax) +
    barRow("Caveman skill (documented ~high)", 1500, "tok/turn", COLORS.base, fpMax);
  document.getElementById("footprint-note").textContent =
    "A guideline that lives in context is paid for every turn. Only Karpathy's text is vendored here, so only it is measured; the Caveman bar is the maintainers' documented upper figure.";
}

fetch("../benchmarks/results/results.json")
  .then((r) => (r.ok ? r.json() : Promise.reject()))
  .then(render)
  .catch(() => render(FALLBACK));
