// ============================================================
// SISTEM FUZZY POLA MAKAN — script.js
// ============================================================

const VAR_LABELS = {
  frekuensi_makan: "Frekuensi Makan",
  sayur_buah:      "Sayur & Buah",
  fast_food:       "Fast Food",
  air_putih:       "Air Putih",
  minuman_manis:   "Min. Manis",
};

const HIMPUNAN = ["rendah", "sedang", "tinggi"];

// ============================================================
// UPDATE SLIDER UI
// ============================================================
function updateSlider(varName, value) {
  const val = parseFloat(value);

  // Update display number
  document.getElementById(`val-${varName}`).textContent = val.toFixed(1);

  // Update slider fill color via CSS custom property
  const slider = document.getElementById(varName);
  const pct = (val / 10) * 100;
  slider.style.setProperty("--fill", pct + "%");

  // Update chips (approximate fuzzification in JS for live feedback)
  updateChips(varName, val);
}

function updateChips(varName, val) {
  const chips = document.querySelectorAll(`#chips-${varName} .chip`);
  const degrees = approximateFuzz(varName, val);

  chips.forEach((chip, i) => {
    const himpunan = HIMPUNAN[i];
    const deg = degrees[himpunan] || 0;
    chip.textContent = `${capitalize(himpunan)}: ${deg.toFixed(2)}`;
    chip.classList.toggle("active", deg > 0);
  });
}

// Approximate JS fuzzification (mirrors Python logic for live chips)
function approximateFuzz(varName, x) {
  const mfs = {
    frekuensi_makan: {
      rendah: trapmf(x, 0, 0, 2, 4),
      sedang: trimf(x, 2, 5, 8),
      tinggi: trapmf(x, 6, 8, 10, 10),
    },
    sayur_buah: {
      rendah: trapmf(x, 0, 0, 2, 5),
      sedang: trimf(x, 3, 5, 7),
      tinggi: trapmf(x, 5, 8, 10, 10),
    },
    fast_food: {
      rendah: trapmf(x, 0, 0, 2, 5),
      sedang: trimf(x, 3, 5, 7),
      tinggi: trapmf(x, 5, 8, 10, 10),
    },
    air_putih: {
      rendah: trapmf(x, 0, 0, 3, 5),
      sedang: trimf(x, 3, 5, 7),
      tinggi: trapmf(x, 5, 8, 10, 10),
    },
    minuman_manis: {
      rendah: trapmf(x, 0, 0, 2, 5),
      sedang: trimf(x, 3, 5, 7),
      tinggi: trapmf(x, 5, 8, 10, 10),
    },
  };
  return mfs[varName] || {};
}

function trimf(x, a, b, c) {
  if (x <= a || x >= c) return 0;
  if (x <= b) return (x - a) / (b - a);
  return (c - x) / (c - b);
}

function trapmf(x, a, b, c, d) {
  if (x <= a || x >= d) return 0;
  if (x <= b) return (x - a) / (b - a || 1);
  if (x <= c) return 1;
  return (d - x) / (d - c || 1);
}

function capitalize(s) {
  return s.charAt(0).toUpperCase() + s.slice(1);
}

// Init all sliders on page load
document.addEventListener("DOMContentLoaded", () => {
  ["frekuensi_makan", "sayur_buah", "fast_food", "air_putih", "minuman_manis"].forEach(v => {
    updateSlider(v, 5);
  });
});

// ============================================================
// SUBMIT KE BACKEND
// ============================================================
async function prosesFuzzy() {
  const inputs = {};
  ["frekuensi_makan", "sayur_buah", "fast_food", "air_putih", "minuman_manis"].forEach(v => {
    inputs[v] = parseFloat(document.getElementById(v).value);
  });

  // Show loading
  document.getElementById("loading").classList.remove("hidden");

  try {
    const res = await fetch("/proses", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(inputs)
    });
    const data = await res.json();

    setTimeout(() => {
      document.getElementById("loading").classList.add("hidden");
      renderResult(data);
    }, 800);

  } catch (err) {
    document.getElementById("loading").classList.add("hidden");
    alert("Error: " + err.message);
  }
}

// ============================================================
// RENDER HASIL
// ============================================================
function renderResult(data) {
  document.getElementById("result-placeholder").classList.add("hidden");
  const content = document.getElementById("result-content");
  content.classList.remove("hidden");

  const crisp = data.crisp_value;
  const kategori = data.kategori;

  // === SCORE GAUGE ===
  document.getElementById("score-number").textContent = crisp.toFixed(1);

  const catEl = document.getElementById("score-category");
  catEl.textContent = kategori;
  catEl.className = "score-category " + kategori.toLowerCase().replace(" ", "_");

  // Animate gauge
  animateGauge(crisp);

  // === STEP 1: FUZZIFIKASI TABLE ===
  renderFuzzTable(data.fuzzifikasi);

  // === STEP 2: INFERENSI ===
  renderRules(data.fired_rules, data.agregasi);

  // === STEP 3: DEFUZZIFIKASI ===
  renderDefuzz(crisp, data.agregasi);

  // === SARAN ===
  renderSaran(data.saran);

  // Smooth scroll to result on mobile
  if (window.innerWidth < 1100) {
    document.getElementById("result-panel").scrollIntoView({ behavior: "smooth" });
  }
}

function animateGauge(value) {
  const totalLength = 251.2; // arc length for semicircle
  const fill = document.getElementById("gauge-fill");
  const needle = document.getElementById("gauge-needle");

  const pct = value / 100;
  const offset = totalLength * (1 - pct);

  // Color based on value
  let color;
  if (value < 35) color = "#ef4444";
  else if (value < 65) color = "#f59e0b";
  else color = "#22c55e";

  fill.style.transition = "stroke-dashoffset 1s ease, stroke 0.5s";
  fill.style.stroke = color;
  fill.style.strokeDashoffset = offset;

  // Needle: rotate from -90 (left) to +90 (right) based on value
  const angle = -90 + (pct * 180);
  needle.style.transition = "transform 1s cubic-bezier(0.34, 1.2, 0.64, 1)";
  needle.setAttribute("transform", `rotate(${angle}, 100, 100)`);

  // Animate number
  animateNumber("score-number", 0, value, 900);
}

function animateNumber(id, from, to, duration) {
  const el = document.getElementById(id);
  const start = performance.now();
  function update(now) {
    const t = Math.min((now - start) / duration, 1);
    const val = from + (to - from) * easeOut(t);
    el.textContent = val.toFixed(1);
    if (t < 1) requestAnimationFrame(update);
  }
  requestAnimationFrame(update);
}

function easeOut(t) { return 1 - Math.pow(1 - t, 3); }

function renderFuzzTable(fuzz) {
  const container = document.getElementById("fuzz-table");

  // Header
  let html = `<div class="fuzz-row" style="font-size:10px;color:var(--text-muted);font-weight:600;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:4px;">
    <div>Variabel</div>
    <div style="text-align:center">Rendah</div>
    <div style="text-align:center">Sedang</div>
    <div style="text-align:center">Tinggi</div>
  </div>`;

  for (const [varName, himpunans] of Object.entries(fuzz)) {
    html += `<div class="fuzz-row">
      <div class="fuzz-var">${VAR_LABELS[varName] || varName}</div>`;

    for (const h of ["rendah", "sedang", "tinggi"]) {
      const val = himpunans[h] || 0;
      const isActive = val > 0;
      html += `<div class="fuzz-cell ${isActive ? 'active' : ''}">
        <div class="label">${capitalize(h)}</div>
        <div class="val">${val.toFixed(3)}</div>
      </div>`;
    }
    html += `</div>`;
  }

  container.innerHTML = html;
}

function renderRules(firedRules, agregasi) {
  const container = document.getElementById("rules-list");

  if (!firedRules || firedRules.length === 0) {
    container.innerHTML = `<div style="font-size:12px;color:var(--text-muted);">Tidak ada rule yang aktif.</div>`;
  } else {
    container.innerHTML = firedRules.map(r => {
      const condText = Object.entries(r.conditions)
        .map(([v, h]) => `${VAR_LABELS[v] || v} = <strong>${capitalize(h)}</strong>`)
        .join(" AND ");
      const outClass = r.output.replace("_", "-");
      return `<div class="rule-item">
        <span class="rule-id">R${r.rule_id}</span>
        <span class="rule-text">IF ${condText}</span>
        <span class="rule-strength">${r.strength.toFixed(3)}</span>
        <span class="rule-output ${r.output}">→ ${capitalize(r.output.replace("_", " "))}</span>
      </div>`;
    }).join("");
  }

  // Agregasi
  const agEl = document.getElementById("agregasi-row");
  agEl.innerHTML = [
    { key: "sehat", label: "Sehat", cls: "sehat" },
    { key: "cukup", label: "Cukup", cls: "cukup" },
    { key: "tidak_sehat", label: "Tidak Sehat", cls: "tidak_sehat" },
  ].map(item => `
    <div class="agregasi-item ${item.cls}">
      <div class="a-label">${item.label}</div>
      <div class="a-val">${(agregasi[item.key] || 0).toFixed(3)}</div>
    </div>
  `).join("");
}

function renderDefuzz(crisp, agregasi) {
  const el = document.getElementById("defuzz-result");
  const cat = crisp < 35 ? "Tidak Sehat" : crisp < 65 ? "Cukup" : "Sehat";
  el.innerHTML = `
    Metode <strong>Centroid</strong> (Center of Gravity) digunakan untuk menghitung nilai crisp output.<br/><br/>
    Formula: <strong>z* = Σ(z · μ(z)) / Σμ(z)</strong><br/><br/>
    Dengan rentang output <strong>0–100</strong> dan agregasi dari ketiga himpunan output
    (Tidak Sehat, Cukup, Sehat), diperoleh nilai crisp:<br/><br/>
    <strong style="font-size:20px;color:var(--accent)">z* = ${crisp.toFixed(2)}</strong>
    &nbsp;→&nbsp; Kategori: <strong>${cat}</strong>
  `;
}

function renderSaran(saranList) {
  const container = document.getElementById("saran-list");
  container.innerHTML = saranList.map((s, i) => `
    <div class="saran-item" style="animation-delay:${i * 0.08}s">
      <div class="saran-dot"></div>
      <div>${s}</div>
    </div>
  `).join("");
}