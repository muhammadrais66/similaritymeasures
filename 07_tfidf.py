import os
import pandas as pd

# ==========================================================
# KONFIGURASI
# ==========================================================

TF_DETAIL_FILE = os.path.join("output", "05_TF_Detail.xlsx")
TF_MATRIX_FILE = os.path.join("output", "06_TF_Matrix.xlsx")
IDF_FILE = os.path.join("output", "08_IDF.xlsx")

OUTPUT_FOLDER = "output"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

print("=" * 70)
print("PERHITUNGAN TF-IDF")
print("=" * 70)

# ==========================================================
# MEMBACA DATA
# ==========================================================

print("\n[1/5] Membaca Data...")

tf_detail = pd.read_excel(TF_DETAIL_FILE)
tf_matrix = pd.read_excel(TF_MATRIX_FILE)
idf_df = pd.read_excel(IDF_FILE)

# Hapus hanya kolom excel otomatis
tf_matrix.drop(
    columns=["Unnamed: 0"],
    errors="ignore",
    inplace=True
)

print("✓ Data berhasil dibaca")
# ==========================================================
# VALIDASI DATA
# ==========================================================

print("\n" + "=" * 70)
print("VALIDASI DATA")
print("=" * 70)

print("Jumlah Produk :", tf_matrix.shape[0])
print("Jumlah Token  :", tf_matrix.shape[1] - 1)

print("\nKolom Pertama")
print(tf_matrix.columns[:5].tolist())

print("\nKolom Terakhir")
print(tf_matrix.columns[-5:].tolist())

# ==========================================================
# MEMBUAT DICTIONARY IDF
# ==========================================================

print("\n[2/5] Membuat Dictionary IDF...")

# Sesuaikan nama kolom token
idf_dict = dict(
    zip(
        idf_df["Token"],
        idf_df["IDF"]
    )
)

print("✓ Dictionary berhasil dibuat")
# ==========================================================
# MENGHITUNG TF-IDF MATRIX
# ==========================================================

print("\n[3/5] Menghitung TF-IDF Matrix...")


# Simpan identitas produk
id_column = tf_matrix.columns[0]


tfidf_matrix = tf_matrix.copy()


# Kalikan setiap token dengan nilai IDF
for token in tfidf_matrix.columns[1:]:

    if token in idf_dict:
        tfidf_matrix[token] = (
            tfidf_matrix[token] *
            idf_dict[token]
        )
    else:
        print("Token tidak ditemukan IDF :", token)


print("✓ Perhitungan TF-IDF selesai")


# ==========================================================
# VALIDASI HASIL
# ==========================================================

print("\n[4/5] Validasi TF-IDF")


print("Jumlah Produk :", tfidf_matrix.shape[0])
print("Jumlah Feature:", tfidf_matrix.shape[1]-1)


print("\nContoh Hasil:")
print(tfidf_matrix.iloc[:5, :10])


# ==========================================================
# SIMPAN HASIL
# ==========================================================

print("\n[5/5] Menyimpan File...")


OUTPUT_FILE = os.path.join(
    OUTPUT_FOLDER,
    "09_TF_IDF_Matrix.xlsx"
)


tfidf_matrix.to_excel(
    OUTPUT_FILE,
    index=False
)


print("\n✓ TF-IDF Matrix berhasil disimpan")
print("File :", OUTPUT_FILE)
print("\nCEK NILAI TF-IDF")

feature_only = tfidf_matrix.drop(
    columns=["id_produk"]
)

print("Jumlah nilai TF-IDF > 0 :", (feature_only > 0).sum().sum())

print("\nNilai TF-IDF terbesar:")
print(
    feature_only.max()
    .sort_values(ascending=False)
    .head(10)
)