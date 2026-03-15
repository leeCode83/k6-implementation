import http from 'k6/http';
import { check, sleep } from 'k6';
import { Trend, Counter, Rate } from 'k6/metrics';

// =============================================================================
// Konfigurasi (stages & thresholds) diambil dari file JSON eksternal.
// Gunakan flag --config untuk memilih jenis test:
//   k6 run --config load-test.json  script.js
//   k6 run --config stress-test.json script.js
//   k6 run --config spike-test.json  script.js
// =============================================================================

const BASE_URL = 'http://127.0.0.1:8000';

// =============================================================================
// CUSTOM METRICS
// Trend   → statistik waktu respon per endpoint (avg, p90, p95, min, max)
// Counter → hitung total kejadian rate-limit (HTTP 429) per endpoint
// Rate    → proporsi cache-hit pada endpoint yang di-cache
// =============================================================================

// --- Waktu respon per endpoint ---
const trendGetBooks     = new Trend('duration_GET_books',        true); // true = tampilkan dalam milidetik
const trendGetBook      = new Trend('duration_GET_books_id',     true);
const trendPostBook     = new Trend('duration_POST_books',       true);
const trendPostBatch    = new Trend('duration_POST_books_batch', true);
const trendPatchBook    = new Trend('duration_PATCH_books_id',   true);

// --- Rate-limit hits (429) ---
// GET /books dan GET /books/{id} masing-masing di-rate-limit 5/menit
const counterRateLimitGetBooks  = new Counter('rate_limit_hits_GET_books');
const counterRateLimitGetBookId = new Counter('rate_limit_hits_GET_books_id');


// --- Cache hits ---
// GET /books dan GET /books/{id} men-cache selama 5 detik (InMemoryBackend)
// fastapi-cache menambahkan header "X-FastAPI-Cache: HIT" saat response dari cache
const rateCacheGetBooks  = new Rate('cache_hit_rate_GET_books');
const rateCacheGetBookId = new Rate('cache_hit_rate_GET_books_id');

// =============================================================================
// SETUP — dijalankan SEKALI sebelum semua VU mulai.
// Membuat 1 buku sebagai fixture untuk endpoint GET/{id}, PATCH, DELETE.
// =============================================================================
export function setup() {
    const payload = JSON.stringify({
        title: 'Buku Setup k6',
        author: 'Penulis Setup',
        year: 2024,
    });
    const params = { headers: { 'Content-Type': 'application/json' } };

    const res = http.post(`${BASE_URL}/books`, payload, params);
    if (res.status === 200) {
        const body = JSON.parse(res.body);
        console.log(`[setup] Buku setup berhasil dibuat, ID: ${body.book.id}`);
        return { bookId: body.book.id };
    } else {
        console.warn(`[setup] Gagal membuat buku setup. Status: ${res.status}, Body: ${res.body}`);
        return { bookId: null };
    }
}

// =============================================================================
// DEFAULT — fungsi utama yang dijalankan terus-menerus oleh setiap VU.
// Memperhatikan:
//   • Rate limit 5 req/menit pada GET /books dan GET /books/{id}
//   • Cache 5 detik pada GET /books dan GET /books/{id}
//   • Sleep adaptif: lebih panjang setelah kena rate limit (429)
// =============================================================================
export default function (data) {

    // -------------------------------------------------------------------------
    // A. GET /books  — RATE LIMIT 5/menit | CACHE 5 detik
    // -------------------------------------------------------------------------
    {
        const res = http.get(`${BASE_URL}/books`, { tags: { name: 'GET /books' } });

        // Catat waktu respon ke custom Trend
        trendGetBooks.add(res.timings.duration);

        // Deteksi cache hit (header X-FastAPI-Cache: HIT)
        const cacheHeader = res.headers['X-Fastapi-Cache'] || res.headers['x-fastapi-cache'] || '';
        const isHit = cacheHeader.toLowerCase() === 'hit';
        rateCacheGetBooks.add(isHit);

        // Deteksi rate limit
        const isRateLimited = res.status === 429;
        if (isRateLimited) counterRateLimitGetBooks.add(1);

        check(res, {
            'GET /books → 200 or 429': (r) => r.status === 200 || r.status === 429,
            'GET /books → bukan 5xx':  (r) => r.status < 500,
        });

        // Jika kena rate limit, tunggu lebih lama agar tidak terus membuang request
        // Rate limit = 5/menit → 1 request setiap ~12 detik aman
        if (isRateLimited) {
            sleep(12);
        } else {
            sleep(1);
        }
    }

    // -------------------------------------------------------------------------
    // B. POST /books/batch  — Tidak ada rate limit, tidak ada cache
    // -------------------------------------------------------------------------
    {
        const payload = JSON.stringify([
            { title: 'Buku Batch 1', author: 'Penulis 1', year: 2020 },
            { title: 'Buku Batch 2', author: 'Penulis 2', year: 2021 },
        ]);
        const params = {
            headers: { 'Content-Type': 'application/json' },
            tags: { name: 'POST /books/batch' },
        };

        const res = http.post(`${BASE_URL}/books/batch`, payload, params);
        trendPostBatch.add(res.timings.duration);

        check(res, {
            'POST /books/batch → 200':   (r) => r.status === 200,
            'POST /books/batch → bukan 5xx': (r) => r.status < 500,
        });

        sleep(0.5);
    }

    // -------------------------------------------------------------------------
    // C. POST /books  — Tidak ada rate limit, tidak ada cache
    // -------------------------------------------------------------------------
    {
        const payload = JSON.stringify({
            title: 'Buku Baru k6',
            author: 'K6 VU',
            year: 2025,
        });
        const params = {
            headers: { 'Content-Type': 'application/json' },
            tags: { name: 'POST /books' },
        };

        const res = http.post(`${BASE_URL}/books`, payload, params);
        trendPostBook.add(res.timings.duration);

        check(res, {
            'POST /books → 200':       (r) => r.status === 200,
            'POST /books → bukan 5xx': (r) => r.status < 500,
        });

        sleep(0.5);
    }

    // -------------------------------------------------------------------------
    // D. Endpoint yang membutuhkan ID (GET /{id}, PATCH /{id})
    //    Gunakan buku yang dibuat di setup().
    //    GET /books/{id} → RATE LIMIT 5/menit | CACHE 5 detik
    // -------------------------------------------------------------------------
    if (data && data.bookId) {

        // D1. GET /books/{id}  — RATE LIMIT 5/menit | CACHE 5 detik
        {
            const res = http.get(
                `${BASE_URL}/books/${data.bookId}`,
                { tags: { name: 'GET /books/{id}' } }
            );
            trendGetBook.add(res.timings.duration);

            const cacheHeader = res.headers['X-Fastapi-Cache'] || res.headers['x-fastapi-cache'] || '';
            const isHit = cacheHeader.toLowerCase() === 'hit';
            rateCacheGetBookId.add(isHit);

            const isRateLimited = res.status === 429;
            if (isRateLimited) counterRateLimitGetBookId.add(1);

            check(res, {
                'GET /books/{id} → 200 or 404 or 429': (r) => r.status === 200 || r.status === 404 || r.status === 429,
                'GET /books/{id} → bukan 5xx':         (r) => r.status < 500,
            });

            if (isRateLimited) {
                sleep(12);
            } else {
                sleep(1);
            }
        }

        // D2. PATCH /books/{id}  — Tidak ada rate limit, tidak ada cache
        {
            const payload = JSON.stringify({ title: 'Judul Update dari k6', author: 'Penulis Update', year: 2025 });
            const params = {
                headers: { 'Content-Type': 'application/json' },
                tags: { name: 'PATCH /books/{id}' },
            };

            const res = http.patch(`${BASE_URL}/books/${data.bookId}`, payload, params);
            trendPatchBook.add(res.timings.duration);

            check(res, {
                'PATCH /books/{id} → 200':       (r) => r.status === 200,
                'PATCH /books/{id} → bukan 5xx': (r) => r.status < 500,
            });

            sleep(0.5);
        }
    }
}

// =============================================================================
// TEARDOWN — dijalankan SEKALI setelah semua VUs selesai.
// Menghapus buku fixture yang dibuat di setup().
// =============================================================================
export function teardown(data) {
    if (data && data.bookId) {
        const res = http.del(`${BASE_URL}/books/${data.bookId}`);
        if (res.status === 200) {
            console.log(`[teardown] Buku setup ID ${data.bookId} berhasil dihapus.`);
        } else {
            console.warn(`[teardown] Gagal menghapus buku ID ${data.bookId}. Status: ${res.status}`);
        }
    }
}
