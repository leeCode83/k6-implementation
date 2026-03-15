# 1. Gunakan base image Python yang stabil dan ringan
FROM python:3.12-slim

# 2. Atur direktori kerja di dalam container
WORKDIR /app

# 3. Salin file requirements ke dalam container
COPY requirements.txt .

# 4. Instal dependensi
RUN pip install --no-cache-dir -r requirements.txt

# 5. Salin seluruh kode program ke dalam container
COPY . .

# 6. Ekspos port yang digunakan FastAPI
EXPOSE 8000

# 7. Perintah untuk menjalankan aplikasi
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
