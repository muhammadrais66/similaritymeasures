import os
import time
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.spatial.distance import pdist

# ==========================================================
# 1. KONFIGURASI
# ==========================================================
BASE_FOLDER = Path(r"C:\skripsi rais\perhitungan similarity")

FEATURE_MATRIX_FILE = BASE_FOLDER / "output" / "15_Feature_Matrix.xlsx"
OUTPUT_FOLDER = BASE_FOLDER / "hasil" / "21_Runtime_Similarity_495510"

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# Jumlah pengulangan untuk setiap titik pengujian.
JUMLAH_PENGULANGAN = 30

# Titik pengujian: 100, 200, ..., 900, dan seluruh dataset 996.
TITIK_UJI = list(range(100, 1000, 100))

# Kolom identitas TIDAK masuk ke feature matrix.
KOLOM_IDENTITAS = [
    "product_name",
    "brand",
    "flavor",
    "volume",
]

# ==========================================================
# 2. FUNGSI BANTU
# ==========================================================
def jumlah_pasangan(n):
    """Jumlah pasangan produk unik, tanpa pasangan diri sendiri."""
    return n * (n - 1) // 2


def validasi_input(feature_matrix):
    """Validasi struktur feature matrix sebelum runtime dihitung."""
    print("=" * 78)
    print("VALIDASI FEATURE MATRIX")
    print("=" * 78)

    jumlah_produk = len(feature_matrix)

    if jumlah_produk != 996:
        raise ValueError(
            f"Dataset harus berjumlah 996 produk, tetapi ditemukan {jumlah_produk}."
        )

    missing_identity = [
        c for c in KOLOM_IDENTITAS if c not in feature_matrix.columns
    ]

    if missing_identity:
        raise ValueError(
            "Kolom identitas berikut tidak ditemukan: " + str(missing_identity)
        )

    feature_columns = [
        c for c in feature_matrix.columns if c not in KOLOM_IDENTITAS
    ]

    if not feature_columns:
        raise ValueError("Tidak ada feature yang dapat dihitung.")

    X = feature_matrix[feature_columns].apply(pd.to_numeric, errors="coerce")

    if X.isna().any().any():
        kolom_nan = X.columns[X.isna().any()].tolist()
        raise ValueError(
            "Feature matrix mengandung NaN/non-numeric pada kolom: "
            + str(kolom_nan[:20])
        )

    X = X.to_numpy(dtype=np.float64, copy=True)

    if not np.isfinite(X).all():
        raise ValueError("Feature matrix mengandung inf/-inf.")

    print(f"Jumlah Produk       : {jumlah_produk}")
    print(f"Jumlah Feature      : {len(feature_columns)}")
    print(f"Jumlah Pasangan     : {jumlah_pasangan(jumlah_produk):,}")
    print(f"Contoh Feature Awal : {feature_columns[:10]}")
    print(f"Contoh Feature Akhir: {feature_columns[-10:]}")
    print()

    if "id_produk" in feature_columns:
        raise ValueError("id_produk terdeteksi sebagai feature. Ini harus dikeluarkan.")

    if "volume_normalisasi" in feature_columns:
        raise ValueError(
            "volume_normalisasi terdeteksi. Feature Matrix final seharusnya memakai "
            "Volume_30 dan Volume_60."
        )

    if "Volume_30" not in feature_columns or "Volume_60" not in feature_columns:
        raise ValueError(
            "Volume_30 dan Volume_60 harus ada sebagai One-Hot feature."
        )

    if "price_normalisasi" not in feature_columns:
        raise ValueError("price_normalisasi tidak ditemukan.")

    print("✓ id_produk tidak digunakan sebagai feature")
    print("✓ Volume_30 dan Volume_60 tersedia")
    print("✓ volume_normalisasi tidak digunakan")
    print("✓ price_normalisasi tersedia")
    print()

    return X, feature_columns


# ==========================================================
# 3. DEFINISI METODE SIMILARITY
# ==========================================================
def hitung_cosine(X):
    """
    Cosine Similarity seluruh pasangan unik.
    pdist menghasilkan jarak cosine = 1 - similarity.
    Maka similarity = 1 - distance.
    """
    distance = pdist(X, metric="cosine")
    similarity = 1.0 - distance
    return similarity


def hitung_jaccard(X_binary):
    """
    Jaccard Similarity seluruh pasangan unik.
    Feature dianggap hadir jika nilainya != 0.
    pdist menghasilkan Jaccard distance.
    Maka similarity = 1 - distance.
    """
    distance = pdist(X_binary, metric="jaccard")
    similarity = 1.0 - distance
    return similarity


def hitung_euclidean(X):
    """
    Euclidean Distance seluruh pasangan unik kemudian dikonversi
    menjadi similarity dengan rumus:

        S = 1 / (1 + D)
    """
    distance = pdist(X, metric="euclidean")
    similarity = 1.0 / (1.0 + distance)
    return similarity


def hitung_manhattan(X):
    """
    Manhattan Distance seluruh pasangan unik kemudian dikonversi
    menjadi similarity dengan rumus:

        S = 1 / (1 + D)
    """
    distance = pdist(X, metric="cityblock")
    similarity = 1.0 / (1.0 + distance)
    return similarity


METODE = {
    "Cosine": hitung_cosine,
    "Jaccard": hitung_jaccard,
    "Euclidean": hitung_euclidean,
    "Manhattan": hitung_manhattan,
}


# ==========================================================
# 4. PENGUKURAN RUNTIME
# ==========================================================
def ukur_runtime(fungsi_metode, X, X_binary, nama_metode, n_produk):
    """
    Mengukur waktu perhitungan seluruh pasangan produk.

    Penting:
    - Yang diukur adalah perhitungan similarity.
    - Tidak mengukur pembacaan Excel.
    - Tidak mengukur pembuatan grafik.
    - Tidak mengukur ranking Top-K.
    - Tidak mengukur preprocessing.
    - Jumlah pasangan = n(n-1)/2.
    """
    data = X_binary if nama_metode == "Jaccard" else X

    waktu = []

    for percobaan in range(JUMLAH_PENGULANGAN):
        mulai = time.perf_counter()

        similarity = fungsi_metode(data)

        selesai = time.perf_counter()
        durasi = selesai - mulai
        waktu.append(durasi)

        # Memastikan hasil benar-benar digunakan sehingga proses tidak
        # dianggap tidak relevan oleh optimisasi runtime Python/NumPy.
        _ = similarity[0] if len(similarity) > 0 else 0.0

    return {
        "Rata-rata (detik)": float(np.mean(waktu)),
        "Median (detik)": float(np.median(waktu)),
        "Minimum (detik)": float(np.min(waktu)),
        "Maksimum (detik)": float(np.max(waktu)),
        "Std Dev (detik)": float(np.std(waktu)),
        "Pengulangan": JUMLAH_PENGULANGAN,
    }


# ==========================================================
# 5. MEMBACA FEATURE MATRIX
# ==========================================================
print()
print("=" * 78)
print("RUNTIME PERHITUNGAN SIMILARITY - 495.510 PASANGAN")
print("=" * 78)
print()

if not FEATURE_MATRIX_FILE.exists():
    raise FileNotFoundError(
        "Feature Matrix tidak ditemukan:\n"
        f"{FEATURE_MATRIX_FILE}\n\n"
        "Pastikan nama file 15_Feature_Matrix.xlsx benar."
    )

print(f"Membaca : {FEATURE_MATRIX_FILE}")
feature_matrix = pd.read_excel(FEATURE_MATRIX_FILE)

X, feature_columns = validasi_input(feature_matrix)

jumlah_produk_total = X.shape[0]

# Konversi biner untuk Jaccard dilakukan DI LUAR timer.
# Ini memastikan yang dibandingkan adalah waktu perhitungan similarity,
# bukan waktu preprocessing.
X_binary = (X != 0).astype(np.uint8)

# ==========================================================
# 6. TITIK PENGUJIAN
# ==========================================================
TITIK_UJI = [n for n in TITIK_UJI if n <= jumlah_produk_total]
if jumlah_produk_total not in TITIK_UJI:
    TITIK_UJI.append(jumlah_produk_total)
TITIK_UJI = sorted(set(TITIK_UJI))

print("Titik Pengujian:")
for n in TITIK_UJI:
    print(
        f"  {n:>4} produk -> {jumlah_pasangan(n):>10,} pasangan unik"
    )
print()

# ==========================================================
# 7. EKSEKUSI RUNTIME
# ==========================================================
semua_hasil = []

for n_produk in TITIK_UJI:
    print("-" * 78)
    print(
        f"PENGUJIAN: {n_produk} PRODUK | "
        f"{jumlah_pasangan(n_produk):,} PASANGAN UNIK"
    )
    print("-" * 78)

    X_n = X[:n_produk]
    X_binary_n = X_binary[:n_produk]

    pasangan = jumlah_pasangan(n_produk)

    for nama_metode, fungsi_metode in METODE.items():
        hasil = ukur_runtime(
            fungsi_metode,
            X_n,
            X_binary_n,
            nama_metode,
            n_produk,
        )

        baris = {
            "Jumlah Produk": n_produk,
            "Jumlah Pasangan Unik": pasangan,
            "Jumlah Feature": X_n.shape[1],
            "Metode": nama_metode,
            **hasil,
        }
        semua_hasil.append(baris)

        print(
            f"{nama_metode:<10} : "
            f"{hasil['Rata-rata (detik)']:.6f} detik "
            f"(median {hasil['Median (detik)']:.6f})"
        )

    print()

runtime_long = pd.DataFrame(semua_hasil)

# Bentuk tabel lebar untuk grafik/perbandingan.
runtime_wide = runtime_long.pivot(
    index=["Jumlah Produk", "Jumlah Pasangan Unik", "Jumlah Feature"],
    columns="Metode",
    values="Rata-rata (detik)",
).reset_index()

# Pastikan urutan kolom metode.
for nama in METODE:
    if nama not in runtime_wide.columns:
        raise ValueError(f"Hasil runtime {nama} tidak ditemukan.")

runtime_wide = runtime_wide[
    [
        "Jumlah Produk",
        "Jumlah Pasangan Unik",
        "Jumlah Feature",
        "Cosine",
        "Jaccard",
        "Euclidean",
        "Manhattan",
    ]
]

# ==========================================================
# 8. VALIDASI AKHIR
# ==========================================================
print()
print("=" * 78)
print("VALIDASI RUNTIME")
print("=" * 78)

baris_diharapkan = len(TITIK_UJI) * 4

if len(runtime_long) != baris_diharapkan:
    raise ValueError(
        f"Jumlah hasil runtime tidak sesuai. "
        f"Diharapkan {baris_diharapkan}, ditemukan {len(runtime_long)}."
    )

pasangan_996 = jumlah_pasangan(996)
if pasangan_996 != 495510:
    raise AssertionError("Perhitungan pasangan 996 tidak menghasilkan 495.510.")

baris_996 = runtime_wide[runtime_wide["Jumlah Produk"] == 996]
if len(baris_996) != 1:
    raise ValueError("Baris runtime untuk 996 produk tidak ditemukan.")

print("✓ 996 produk")
print("✓ 495.510 pasangan unik")
print("✓ 4 metode")
print(f"✓ {JUMLAH_PENGULANGAN} pengulangan per metode/titik uji")
print(f"✓ Total baris runtime: {len(runtime_long)}")
print()

print("RUNTIME PADA 996 PRODUK")
print(runtime_wide[runtime_wide["Jumlah Produk"] == 996].to_string(index=False))

# ==========================================================
# 9. SIMPAN EXCEL
# ==========================================================
excel_file = OUTPUT_FOLDER / "Runtime_Similarity_495510_Pasangan.xlsx"

with pd.ExcelWriter(excel_file, engine="openpyxl") as writer:
    runtime_wide.to_excel(
        writer,
        sheet_name="Runtime_Perbandingan",
        index=False,
    )

    runtime_long.to_excel(
        writer,
        sheet_name="Runtime_30_Pengulangan",
        index=False,
    )

    tabel_pasangan = pd.DataFrame({
        "Jumlah Produk": TITIK_UJI,
        "Jumlah Pasangan Unik": [jumlah_pasangan(n) for n in TITIK_UJI],
        "Rumus": ["n(n-1)/2"] * len(TITIK_UJI),
    })
    tabel_pasangan.to_excel(
        writer,
        sheet_name="Jumlah_Pasangan",
        index=False,
    )

    metadata = pd.DataFrame({
        "Parameter": [
            "Dataset",
            "Jumlah Produk",
            "Jumlah Feature",
            "Pasangan pada 996 Produk",
            "Pengulangan",
            "Metode",
            "Cosine",
            "Jaccard",
            "Euclidean",
            "Manhattan",
            "Euclidean/Manhattan Similarity",
            "Jaccard Feature",
            "Feature Matrix",
        ],
        "Nilai": [
            "Liquid Vape",
            jumlah_produk_total,
            len(feature_columns),
            pasangan_996,
            JUMLAH_PENGULANGAN,
            "Cosine, Jaccard, Euclidean, Manhattan",
            "1 - cosine distance",
            "1 - Jaccard distance pada fitur non-zero",
            "1 / (1 + Euclidean distance)",
            "1 / (1 + Manhattan distance)",
            "S = 1/(1+D)",
            "Nilai feature != 0 dianggap hadir",
            str(FEATURE_MATRIX_FILE),
        ],
    })
    metadata.to_excel(
        writer,
        sheet_name="Metadata",
        index=False,
    )

# ==========================================================
# 10. GRAFIK GABUNGAN RUNTIME
# ==========================================================
plt.figure(figsize=(12, 7))

for nama_metode, marker in [
    ("Cosine", "o"),
    ("Jaccard", "s"),
    ("Euclidean", "^"),
    ("Manhattan", "D"),
]:
    plt.plot(
        runtime_wide["Jumlah Produk"],
        runtime_wide[nama_metode],
        marker=marker,
        linewidth=2,
        label=nama_metode,
    )

plt.title(
    "Perbandingan Waktu Komputasi Metode Similarity",
    fontsize=15,
    fontweight="bold",
)
plt.xlabel("Jumlah Produk")
plt.ylabel("Waktu Komputasi (detik)")
plt.xticks(TITIK_UJI)
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()

grafik_gabungan = OUTPUT_FOLDER / "01_Runtime_Gabungan_4_Metode.png"
plt.savefig(grafik_gabungan, dpi=300, bbox_inches="tight")
plt.close()

# ==========================================================
# 11. GRAFIK INDIVIDUAL SETIAP METODE
# ==========================================================
def buat_grafik_individual(nama_metode, nomor):
    plt.figure(figsize=(11, 6))

    plt.plot(
        runtime_wide["Jumlah Produk"],
        runtime_wide[nama_metode],
        marker="o",
        linewidth=2,
    )

    plt.title(
        f"Waktu Komputasi {nama_metode} Similarity",
        fontsize=15,
        fontweight="bold",
    )
    plt.xlabel("Jumlah Produk")
    plt.ylabel("Waktu Komputasi (detik)")
    plt.xticks(TITIK_UJI)
    plt.grid(True, alpha=0.3)

    for x, y in zip(
        runtime_wide["Jumlah Produk"],
        runtime_wide[nama_metode],
    ):
        plt.text(
            x,
            y,
            f"{y:.6f}",
            fontsize=8,
            ha="center",
            va="bottom",
        )

    plt.tight_layout()
    output = OUTPUT_FOLDER / f"{nomor}_Runtime_{nama_metode}.png"
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close()
    return output


file_grafik_individual = []
for nomor, nama_metode in zip(
    ["02", "03", "04", "05"],
    ["Cosine", "Jaccard", "Euclidean", "Manhattan"],
):
    file_grafik_individual.append(
        buat_grafik_individual(nama_metode, nomor)
    )

# ==========================================================
# 12. GRAFIK BATANG PADA 996 PRODUK
# ==========================================================
baris = runtime_wide[runtime_wide["Jumlah Produk"] == 996].iloc[0]

nama_metode = ["Cosine", "Jaccard", "Euclidean", "Manhattan"]
nilai_runtime = [float(baris[m]) for m in nama_metode]

plt.figure(figsize=(10, 6))
bars = plt.bar(nama_metode, nilai_runtime, edgecolor="black")

plt.title(
    "Perbandingan Waktu Komputasi pada 996 Produk",
    fontsize=15,
    fontweight="bold",
)
plt.xlabel("Metode Similarity")
plt.ylabel("Waktu Komputasi (detik)")
plt.grid(axis="y", alpha=0.3)

for bar, nilai in zip(bars, nilai_runtime):
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        nilai,
        f"{nilai:.6f}",
        ha="center",
        va="bottom",
        fontsize=9,
    )

plt.tight_layout()
grafik_bar = OUTPUT_FOLDER / "06_Runtime_Bar_996_495510_Pasangan.png"
plt.savefig(grafik_bar, dpi=300, bbox_inches="tight")
plt.close()

# ==========================================================
# 13. GRAFIK JUMLAH PASANGAN
# ==========================================================
plt.figure(figsize=(11, 6))
plt.plot(
    TITIK_UJI,
    [jumlah_pasangan(n) for n in TITIK_UJI],
    marker="o",
    linewidth=2,
)
plt.title(
    "Pertumbuhan Jumlah Pasangan Produk",
    fontsize=15,
    fontweight="bold",
)
plt.xlabel("Jumlah Produk")
plt.ylabel("Jumlah Pasangan Unik")
plt.xticks(TITIK_UJI)
plt.grid(True, alpha=0.3)

for x, y in zip(TITIK_UJI, [jumlah_pasangan(n) for n in TITIK_UJI]):
    plt.text(
        x,
        y,
        f"{y:,}",
        fontsize=8,
        ha="center",
        va="bottom",
    )

plt.tight_layout()
grafik_pasangan = OUTPUT_FOLDER / "07_Jumlah_Pasangan_Produk.png"
plt.savefig(grafik_pasangan, dpi=300, bbox_inches="tight")
plt.close()

# ==========================================================
# 14. LAPORAN TEKS
# ==========================================================
metode_tercepat = nama_metode[int(np.argmin(nilai_runtime))]
metode_terlama = nama_metode[int(np.argmax(nilai_runtime))]

laporan_file = OUTPUT_FOLDER / "08_Interpretasi_Runtime.txt"

with open(laporan_file, "w", encoding="utf-8") as f:
    f.write("HASIL PERHITUNGAN RUNTIME METODE SIMILARITY\n")
    f.write("=" * 78 + "\n\n")
    f.write("Dataset                 : 996 produk\n")
    f.write(f"Jumlah feature         : {len(feature_columns)}\n")
    f.write("Jumlah pasangan unik   : 495.510\n")
    f.write("Rumus pasangan         : n(n-1)/2\n")
    f.write(f"Pengulangan             : {JUMLAH_PENGULANGAN} kali\n\n")

    f.write("HASIL RUNTIME PADA 996 PRODUK\n")
    f.write("-" * 78 + "\n")
    for metode, nilai in zip(nama_metode, nilai_runtime):
        f.write(f"{metode:<12}: {nilai:.6f} detik\n")

    f.write("\n")
    f.write(f"Runtime tercepat        : {metode_tercepat}\n")
    f.write(f"Runtime terlama         : {metode_terlama}\n")
    f.write("\n")
    f.write("Catatan metodologi:\n")
    f.write(
        "Runtime mengukur proses perhitungan similarity seluruh pasangan "
        "produk unik, bukan waktu ranking Top-K dari matrix similarity yang "
        "sudah tersedia.\n"
    )
    f.write(
        "Untuk 996 produk, jumlah pasangan unik adalah 996 x 995 / 2 = 495.510.\n"
    )

# ==========================================================
# 15. OUTPUT AKHIR
# ==========================================================
print()
print("=" * 78)
print("RUNTIME SELESAI")
print("=" * 78)
print()
print(f"Folder output : {OUTPUT_FOLDER}")
print()
print("File yang dibuat:")
print(f"1. {excel_file.name}")
print(f"2. {grafik_gabungan.name}")
for file_grafik in file_grafik_individual:
    print(f"   - {file_grafik.name}")
print(f"3. {grafik_bar.name}")
print(f"4. {grafik_pasangan.name}")
print(f"5. {laporan_file.name}")
print()
print("KONFIRMASI UTAMA")
print(f"996 produk          -> {jumlah_pasangan(996):,} pasangan unik")
print("495.510 pasangan    -> perhitungan similarity seluruh pasangan")
print("4 metode            -> Cosine, Jaccard, Euclidean, Manhattan")
print(f"30 pengulangan      -> setiap metode pada setiap ukuran dataset")
print("=" * 78)