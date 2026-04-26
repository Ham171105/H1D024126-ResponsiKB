/* ============================================================
   SISTEM PAKAR GANGGUAN TIDUR — script.js
   Handles: star generation, question rendering,
            answer state, fetch to /diagnosa, result rendering
   ============================================================ */

// ── State ─────────────────────────────────────────────────────
const state = {
    pertanyaan: [],
    jawaban: {}          // { "sulit_tidur": true/false, ... }
};

// ── DOM refs ──────────────────────────────────────────────────
const heroSection    = document.getElementById('hero');
const formSection    = document.getElementById('form-section');
const resultSection  = document.getElementById('result-section');
const cardsContainer = document.getElementById('cards-container');
const resultContainer= document.getElementById('result-container');
const progressFill   = document.getElementById('progress-fill');
const progressText   = document.getElementById('progress-text');
const progressPct    = document.getElementById('progress-pct');
const btnResult      = document.getElementById('btn-result');
const loading        = document.getElementById('loading');

// ============================================================
// INIT — Generate stars & load questions from backend
// ============================================================
(function init() {
    generateStars();
    fetchPertanyaan();
})();

function generateStars() {
    const container = document.getElementById('stars');
    for (let i = 0; i < 80; i++) {
        const star = document.createElement('div');
        star.className = 'star';
        const size = Math.random() * 2.5 + 0.5;
        star.style.cssText = `
            width: ${size}px; height: ${size}px;
            left: ${Math.random() * 100}%;
            top: ${Math.random() * 100}%;
            --dur: ${Math.random() * 3 + 2}s;
            --delay: ${Math.random() * 4}s;
        `;
        container.appendChild(star);
    }
}

async function fetchPertanyaan() {
    try {
        const res = await fetch('/pertanyaan');
        const data = await res.json();
        state.pertanyaan = data.pertanyaan;
        document.getElementById('total-q').textContent = state.pertanyaan.length;
        renderCards();
    } catch (e) {
        console.error('Gagal memuat pertanyaan:', e);
    }
}

// ============================================================
// NAVIGATION
// ============================================================
function mulaiDiagnosa() {
    heroSection.classList.add('hidden');
    formSection.classList.remove('hidden');
    resultSection.classList.add('hidden');
    window.scrollTo({ top: 0, behavior: 'smooth' });
    updateProgress();
}

function kembaliKeHero() {
    formSection.classList.add('hidden');
    heroSection.classList.remove('hidden');
    resultSection.classList.add('hidden');
}

function ulangDiagnosa() {
    // Reset state
    state.jawaban = {};
    resultSection.classList.add('hidden');
    formSection.classList.remove('hidden');
    // Clear all card active states
    document.querySelectorAll('.q-card').forEach(card => {
        card.classList.remove('answered-yes', 'answered-no');
    });
    document.querySelectorAll('.btn-ya, .btn-tidak').forEach(btn => {
        btn.classList.remove('active');
    });
    document.querySelectorAll('.q-status').forEach(el => {
        el.className = 'q-status';
        el.textContent = '';
    });
    updateProgress();
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// ============================================================
// RENDER QUESTION CARDS
// ============================================================
function renderCards() {
    cardsContainer.innerHTML = '';

    state.pertanyaan.forEach((q, idx) => {
        const card = document.createElement('div');
        card.className = 'q-card';
        card.id = `card-${q.id}`;

        card.innerHTML = `
            <div class="q-icon">${q.icon}</div>
            <div class="q-body">
                <p class="q-text">${idx + 1}. ${q.teks}</p>
                <p class="q-detail">${q.detail}</p>
                <div class="q-btns">
                    <button class="btn-ya"  id="ya-${q.id}"    onclick="pilihJawaban('${q.id}', true)">✓ Ya</button>
                    <button class="btn-tidak" id="tidak-${q.id}" onclick="pilihJawaban('${q.id}', false)">✕ Tidak</button>
                </div>
            </div>
            <div class="q-status" id="status-${q.id}"></div>
        `;

        cardsContainer.appendChild(card);
    });
}

// ============================================================
// HANDLE ANSWER — Forward state update
// ============================================================
function pilihJawaban(id, value) {
    state.jawaban[id] = value;

    const card   = document.getElementById(`card-${id}`);
    const yaBtn  = document.getElementById(`ya-${id}`);
    const tidakBtn = document.getElementById(`tidak-${id}`);
    const status = document.getElementById(`status-${id}`);

    // Visual feedback
    card.classList.remove('answered-yes', 'answered-no');
    yaBtn.classList.remove('active');
    tidakBtn.classList.remove('active');

    if (value === true) {
        card.classList.add('answered-yes');
        yaBtn.classList.add('active');
        status.className = 'q-status yes';
        status.textContent = '✓';
    } else {
        card.classList.add('answered-no');
        tidakBtn.classList.add('active');
        status.className = 'q-status no';
        status.textContent = '✕';
    }

    updateProgress();
}

// ============================================================
// PROGRESS BAR UPDATE
// ============================================================
function updateProgress() {
    const total    = state.pertanyaan.length;
    const answered = Object.keys(state.jawaban).length;
    const pct      = total > 0 ? Math.round((answered / total) * 100) : 0;

    progressFill.style.width = `${pct}%`;
    progressText.textContent = `Indikator ${Math.min(answered + 1, total)} dari ${total}`;
    progressPct.textContent  = `${pct}%`;

    // Enable result button only when all answered
    if (answered === total) {
        btnResult.classList.add('ready');
    } else {
        btnResult.classList.remove('ready');
    }
}

// ============================================================
// SUBMIT — FETCH /diagnosa (Forward Chaining via Flask)
// ============================================================
async function lihatHasil() {
    const answered = Object.keys(state.jawaban).length;
    if (answered < state.pertanyaan.length) {
        showToast(`Terdapat ${state.pertanyaan.length - answered} indikator klinis yang belum dijawab. Harap lengkapi seluruh isian.`);
        return;
    }

    // Show loading
    loading.classList.remove('hidden');

    try {
        const res = await fetch('/diagnosa', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ jawaban: state.jawaban })
        });

        const data = await res.json();

        // Simulate brief analysis delay for UX
        await delay(1400);

        loading.classList.add('hidden');
        renderResult(data);

        formSection.classList.add('hidden');
        resultSection.classList.remove('hidden');
        window.scrollTo({ top: 0, behavior: 'smooth' });

    } catch (e) {
        loading.classList.add('hidden');
        console.error('Error:', e);
        showToast('Terjadi gangguan koneksi ke server. Silakan coba kembali.');
    }
}

// ============================================================
// RENDER RESULT
// ============================================================
function renderResult(data) {
    resultContainer.innerHTML = '';

    if (data.status === 'ditemukan') {
        const d = data.diagnosa;
        const tingkatClass = d.tingkat.toLowerCase();
        const tingkatEmoji = { ringan: '🟡', sedang: '🟠', berat: '🔴' }[tingkatClass] || '⚪';

        // Map gejala ID → label (from loaded pertanyaan)
        const labelMap = {};
        state.pertanyaan.forEach(q => { labelMap[q.id] = q.teks.replace(/\?/, '').trim(); });

        const gejalaTagsHtml = data.gejala_terpenuhi
            .map(g => `<span class="gejala-tag">✓ ${labelMap[g] || g}</span>`)
            .join('');

        const solusiHtml = d.solusi
            .map((s, i) => `
                <div class="solution-item">
                    <div class="solution-num">${i + 1}</div>
                    <div class="solution-text">${s}</div>
                </div>
            `).join('');

        resultContainer.innerHTML = `
            <div class="result-card">
                <div class="result-header" style="border-top: 4px solid ${d.warna}">
                    <div class="result-badge-row">
                        <span class="result-badge ${tingkatClass}">${tingkatEmoji} Tingkat: ${d.tingkat}</span>
                        <div class="result-score-wrap">
                            <span class="result-score-label">Kecocokan</span>
                            <div class="result-score-bar">
                                <div class="result-score-fill" id="score-fill" style="background:${d.warna}; width:0%"></div>
                            </div>
                            <span class="result-score-label"><strong>${data.skor_kecocokan}%</strong></span>
                        </div>
                    </div>
                    <span class="result-icon">🔍</span>
                    <div class="result-title" style="color:${d.warna}">${d.judul}</div>
                    <div class="result-desc">${d.deskripsi}</div>
                </div>

                <div class="gejala-wrap">
                    <h3>Gejala yang Terdeteksi</h3>
                    <div class="gejala-tags">${gejalaTagsHtml}</div>
                </div>

                <div class="solutions-wrap">
                    <h3>Rekomendasi & Solusi</h3>
                    ${solusiHtml}
                </div>
            </div>

            <div class="disclaimer">
                <span class="disclaimer-icon">⚠️</span>
                <span>Hasil ini merupakan panduan awal berdasarkan gejala yang Anda laporkan.
                Ini <strong>bukan pengganti diagnosis medis</strong>. Jika gangguan tidur berlanjut
                lebih dari 2 minggu, segera konsultasikan dengan dokter atau tenaga kesehatan profesional.</span>
            </div>
        `;

        // Animate score bar
        requestAnimationFrame(() => {
            setTimeout(() => {
                document.getElementById('score-fill').style.width = `${data.skor_kecocokan}%`;
            }, 300);
        });

    } else {
        // No diagnosis or insufficient symptoms
        const isEmpty = data.status === 'tidak_ada_gejala';
        const icon    = isEmpty ? '❓' : '🔎';
        const judul   = isEmpty ? 'Tidak Ada Gejala Terdeteksi' : 'Gejala Belum Cukup Spesifik';

        const tipsHtml = (data.saran_umum || [
            'Jawab pertanyaan dengan lebih jujur sesuai kondisi Anda',
            'Perhatikan pola tidur Anda selama beberapa hari ke depan',
            'Konsultasikan langsung ke dokter jika merasa ada gangguan tidur'
        ]).map(t => `<div class="tip-item">${t}</div>`).join('');

        resultContainer.innerHTML = `
            <div class="result-empty">
                <span class="result-empty-icon">${icon}</span>
                <h2>${judul}</h2>
                <p>${data.pesan}</p>
                <div class="general-tips">
                    <h4>Saran Umum</h4>
                    ${tipsHtml}
                </div>
            </div>

            <div class="disclaimer">
                <span class="disclaimer-icon">💡</span>
                <span>Coba jawab kembali pertanyaan dengan lebih detail, atau catat gejala Anda
                selama beberapa hari sebelum melakukan diagnosa ulang.</span>
            </div>
        `;
    }
}

// ============================================================
// UTILITIES
// ============================================================
function delay(ms) { return new Promise(r => setTimeout(r, ms)); }

function showToast(msg) {
    const existing = document.querySelector('.toast');
    if (existing) existing.remove();

    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.textContent = msg;
    toast.style.cssText = `
        position: fixed; bottom: 32px; left: 50%; transform: translateX(-50%);
        background: #1a1b2e; border: 1px solid rgba(99,102,241,0.4);
        color: #e2e4f0; padding: 12px 24px; border-radius: 100px;
        font-family: 'Sora', sans-serif; font-size: 0.85rem;
        z-index: 200; animation: fade-up 0.3s ease;
        box-shadow: 0 8px 32px rgba(0,0,0,0.4);
    `;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
}
