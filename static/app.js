/**
 * Ürün Görsel Arama — Frontend Application Logic
 */

(function () {
    'use strict';

    // ── DOM Elements ───────────────────────────────────────────────
    const uploadZone     = document.getElementById('uploadZone');
    const uploadContent  = document.getElementById('uploadContent');
    const uploadPreview  = document.getElementById('uploadPreview');
    const previewImage   = document.getElementById('previewImage');
    const fileInput      = document.getElementById('fileInput');
    const clearBtn       = document.getElementById('clearBtn');
    const searchBtn      = document.getElementById('searchBtn');
    const loading        = document.getElementById('loading');
    const resultsSection = document.getElementById('resultsSection');
    const queryInfo      = document.getElementById('queryInfo');
    const exactGroup     = document.getElementById('exactGroup');
    const similarGroup   = document.getElementById('similarGroup');
    const exactGrid      = document.getElementById('exactGrid');
    const similarGrid    = document.getElementById('similarGrid');
    const exactCount     = document.getElementById('exactCount');
    const similarCount   = document.getElementById('similarCount');
    const noResults      = document.getElementById('noResults');
    const statsText      = document.getElementById('statsText');

    let selectedFile = null;

    // ── Init ───────────────────────────────────────────────────────
    loadStats();

    // ── Upload Zone Events ─────────────────────────────────────────
    uploadZone.addEventListener('click', (e) => {
        if (e.target.closest('.clear-btn')) return;
        fileInput.click();
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length) handleFile(e.target.files[0]);
    });

    // Drag & Drop
    uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadZone.classList.add('drag-over');
    });

    uploadZone.addEventListener('dragleave', () => {
        uploadZone.classList.remove('drag-over');
    });

    uploadZone.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadZone.classList.remove('drag-over');
        if (e.dataTransfer.files.length) handleFile(e.dataTransfer.files[0]);
    });

    clearBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        resetUpload();
    });

    searchBtn.addEventListener('click', performSearch);

    // ── File Handling ──────────────────────────────────────────────
    function handleFile(file) {
        if (!file.type.startsWith('image/')) {
            alert('Lütfen bir görsel dosyası seçin.');
            return;
        }

        selectedFile = file;

        const reader = new FileReader();
        reader.onload = (e) => {
            previewImage.src = e.target.result;
            uploadContent.style.display = 'none';
            uploadPreview.style.display = 'flex';
            searchBtn.disabled = false;
        };
        reader.readAsDataURL(file);
    }

    function resetUpload() {
        selectedFile = null;
        fileInput.value = '';
        previewImage.src = '';
        uploadPreview.style.display = 'none';
        uploadContent.style.display = 'flex';
        searchBtn.disabled = true;
        resultsSection.style.display = 'none';
    }

    // ── Search ─────────────────────────────────────────────────────
    async function performSearch() {
        if (!selectedFile) return;

        // UI state: loading
        searchBtn.disabled = true;
        loading.style.display = 'flex';
        resultsSection.style.display = 'none';

        const formData = new FormData();
        formData.append('file', selectedFile);

        try {
            const resp = await fetch('/api/search', {
                method: 'POST',
                body: formData,
            });

            if (!resp.ok) {
                throw new Error(`API Error: ${resp.status}`);
            }

            const data = await resp.json();
            renderResults(data);
        } catch (err) {
            console.error('Search failed:', err);
            alert('Arama sırasında bir hata oluştu. Lütfen tekrar deneyin.');
        } finally {
            loading.style.display = 'none';
            searchBtn.disabled = false;
        }
    }

    // ── Render Results ─────────────────────────────────────────────
    function renderResults(data) {
        const { exact_matches, similar_products, query_time_ms } = data;

        // Query info
        queryInfo.textContent = `Arama süresi: ${query_time_ms.toFixed(0)} ms  •  ${exact_matches.length + similar_products.length} sonuç bulundu`;

        // Exact matches
        if (exact_matches.length > 0) {
            exactGrid.innerHTML = exact_matches.map(p => productCard(p, 'exact')).join('');
            exactCount.textContent = `${exact_matches.length} ürün`;
            exactGroup.style.display = 'block';
        } else {
            exactGroup.style.display = 'none';
        }

        // Similar products
        if (similar_products.length > 0) {
            similarGrid.innerHTML = similar_products.map(p => productCard(p, 'similar')).join('');
            similarCount.textContent = `${similar_products.length} ürün`;
            similarGroup.style.display = 'block';
        } else {
            similarGroup.style.display = 'none';
        }

        // No results
        if (exact_matches.length === 0 && similar_products.length === 0) {
            noResults.style.display = 'block';
        } else {
            noResults.style.display = 'none';
        }

        // Stagger card animations
        const cards = document.querySelectorAll('.product-card');
        cards.forEach((card, i) => {
            card.style.animationDelay = `${i * 60}ms`;
        });

        resultsSection.style.display = 'block';
        resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    function productCard(product, type) {
        const scorePct = (product.score * 100).toFixed(1);
        const brand = escapeHtml(product.brand || '');
        const name  = escapeHtml(product.name || 'İsimsiz Ürün');
        const cat   = escapeHtml(product.category || '');
        const imgSrc = `/api/product-image/${encodeURIComponent(product.image_path)}`;

        return `
            <div class="product-card">
                <div class="card-image">
                    <img src="${imgSrc}" alt="${name}" loading="lazy"
                         onerror="this.src='data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><rect fill=%22%231a1a26%22 width=%22100%22 height=%22100%22/><text x=%2250%25%22 y=%2250%25%22 dominant-baseline=%22middle%22 text-anchor=%22middle%22 fill=%22%235a5f6e%22 font-size=%2212%22>No Image</text></svg>'">
                    <span class="card-score ${type}">%${scorePct}</span>
                </div>
                <div class="card-body">
                    ${brand ? `<div class="card-brand">${brand}</div>` : ''}
                    <div class="card-name">${name}</div>
                    ${cat ? `<div class="card-category">${cat}</div>` : ''}
                </div>
            </div>
        `;
    }

    // ── Stats ──────────────────────────────────────────────────────
    async function loadStats() {
        try {
            const resp = await fetch('/api/stats');
            if (!resp.ok) throw new Error('Stats failed');
            const data = await resp.json();
            const vecCount = data.vectors_in_qdrant?.points_count || 0;
            statsText.textContent = `${vecCount} vektör`;
        } catch {
            statsText.textContent = 'Bağlantı bekleniyor...';
        }
    }

    // ── Helpers ────────────────────────────────────────────────────
    function escapeHtml(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }
})();
