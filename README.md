# K6 Integration API - Performance Testing Lab

Proyek ini dirancang untuk mempelajari fundamental **Performance Testing** menggunakan **Grafana K6**, serta implementasi dasar **Docker** dan **Kubernetes (K8s)** dalam sebuah ekosistem API berbasis **FastAPI**.

## 🚀 Fitur Utama
- **API (FastAPI)**: CRUD Buku dengan integrasi Supabase (PostgreSQL).
- **Caching**: Menggunakan `fastapi-cache2` untuk optimasi response.
- **Rate Limiting**: Pembatasan request per menit pada endpoint tertentu.
- **Performance Test (K6)**: Script pengujian beban (Load, Stress, Spike) yang komprehensif.
- **Containerization**: Dockerfile dan Docker Compose siap pakai.
- **Orchestration**: Manifest Kubernetes (Deployment & Service).

---

## 🛠️ Persyaratan Sistem
Sebelum memulai, pastikan Anda telah menginstal:
- [Python 3.10+](https://www.python.org/)
- [Docker & Docker Compose](https://www.docker.com/)
- [Grafana K6](https://k6.io/docs/getting-started/installation/)
- [Minikube](https://minikube.sigs.k8s.io/docs/start/) (untuk simulasi Kubernetes)
- [Supabase CLI](https://supabase.com/docs/guides/cli) (untuk database lokal)

---

## 🏃 Cara Menjalankan

### 1. Persiapan Database (Supabase Local)
Jalankan Supabase secara lokal untuk menyediakan PostgreSQL:
```bash
supabase start
```
Pastikan file `.env` sudah dikonfigurasi dengan `SUPABASE_URL` dan `SUPABASE_KEY` yang sesuai dari output `supabase status`.

### 2. Menjalankan secara Lokal (Development)
```bash
# Install dependencies
pip install -r requirements.txt

# Jalankan server
uvicorn main:app --reload
```
API akan tersedia di [http://127.0.0.1:8000](http://127.0.0.1:8000).

### 3. Menjalankan dengan Docker Compose
```bash
docker-compose up --build
```

### 4. Deploy ke Kubernetes (Minikube)
```bash
# Pastikan minikube berjalan
minikube start

# Terapkan manifest
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml

# Cek status
kubectl get pods
```

---

## 📊 Performance Testing dengan K6

Masuk ke direktori `test/` dan jalankan pengujian sesuai skenario:

### Load Test
Mensimulasikan beban normal yang diharapkan pada sistem.
```bash
k6 run --config load-test.json script.js
```

### Stress Test
Menguji batas kemampuan sistem hingga terjadi kegagalan.
```bash
k6 run --config stress-test.json script.js
```

### Spike Test
Menguji ketahanan sistem terhadap lonjakan trafik yang tiba-tiba.
```bash
k6 run --config spike-test.json script.js
```

> **Catatan**: Script `script.js` dilengkapi dengan integrasi custom metrics untuk memantau waktu respon, rate-limit hits, dan cache hits.

---

## 📂 Struktur Folder
- `app/`: Logika utama aplikasi (Service & Router).
- `k8s/`: File manifest Kubernetes.
- `supabase/`: Konfigurasi database lokal.
- `test/`: Script dan konfigurasi K6.
- `main.py`: Entry point FastAPI.
- `Dockerfile`: Definisi image aplikasi.
- `docker-compose.yml`: Konfigurasi orchestrator lokal.

---

## 🎓 Materi Pembelajaran
Melalui proyek ini, Anda akan mempelajari:
1. **Docker**: Cara mem-package aplikasi ke dalam container.
2. **Kubernetes**: Dasar-dasar deployment dan service discovery.
3. **K6**: Membuat script testing, mendefinisikan threshold, dan menganalisis metrik.
4. **API Optimization**: Implementasi cache dan throttling untuk menjaga performa sistem.
