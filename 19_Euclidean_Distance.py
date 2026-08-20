import math
import os

import numpy as np
import pandas as pd
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

# ==========================================================
# FOLDER
# ==========================================================

INPUT_FILE = r"C:\skripsi rais\perhitungan similarity\output\15_Feature_Matrix.xlsx"

OUTPUT_FOLDER = r"C:\skripsi rais\perhitungan similarity\hasil"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ==========================================================
# MEMBACA DATA
# ==========================================================

print("="*70)
print("MEMBACA FEATURE MATRIX")
print("="*70)

df = pd.read_excel(INPUT_FILE)

print()

print("Jumlah Produk :", len(df))
print("Jumlah Kolom  :", len(df.columns))

# ==========================================================
# KOLOM IDENTITAS
# ==========================================================

identity_columns = [
    "product_name",
    "brand",
    "flavor",
    "volume"
]



# ==========================================================
# FEATURE MATRIX
# ==========================================================

feature_df = df.drop(
    columns=identity_columns,
    errors="ignore"
)

feature_matrix = feature_df.astype(float).to_numpy()
print("Jumlah Feature :", feature_matrix.shape[1])

assert feature_matrix.shape[1] == 769, \
    f"Jumlah feature salah: {feature_matrix.shape[1]}"
if np.isnan(feature_matrix).any():
    raise ValueError("Feature Matrix masih mengandung NaN")
print("Tipe Data :", feature_matrix.dtype)
print()
print("="*70)
print("INFORMASI FEATURE MATRIX")
print("="*70)

print("Jumlah Produk :", feature_matrix.shape[0])
print("Jumlah Feature:", feature_matrix.shape[1])
print("TF-IDF + OneHot + Price :", feature_matrix.shape[1])

# ==========================================================
# FUNGSI DOT PRODUCT
# ==========================================================

def dot_product(A, B):

    total = 0.0

    for a, b in zip(A, B):
        total += a * b

    return total

# ==========================================================
# FUNGSI NORMA VEKTOR
# ==========================================================

def vector_norm(A):

    jumlah = 0.0

    for nilai in A:
        jumlah += nilai ** 2

    return math.sqrt(jumlah)

# ==========================================================
# EUCLIDEAN DISTANCE MANUAL
# ==========================================================

def euclidean_distance(A, B):

    jumlah = 0.0

    for k in range(len(A)):

        selisih = A[k] - B[k]
        jumlah += selisih ** 2

    return math.sqrt(jumlah)

# ==========================================================
# PERHITUNGAN EUCLIDEAN DISTANCE
# ==========================================================

print()
print("="*70)
print("MENGHITUNG EUCLIDEAN DISTANCE")
print("="*70)

jumlah_produk = feature_matrix.shape[0]

distance_matrix = np.zeros((jumlah_produk, jumlah_produk))
similarity_matrix = np.zeros((jumlah_produk, jumlah_produk))
for i in range(jumlah_produk):

    if (i + 1) % 50 == 0 or i == jumlah_produk - 1:
        print(f"Memproses {i+1}/{jumlah_produk}")

    for j in range(i, jumlah_produk):

        nilai_euclidean = euclidean_distance(
            feature_matrix[i],
            feature_matrix[j]
        )

        nilai_similarity = 1 / (1 + nilai_euclidean)

        distance_matrix[i, j] = nilai_euclidean
        distance_matrix[j, i] = nilai_euclidean

        similarity_matrix[i, j] = nilai_similarity
        similarity_matrix[j, i] = nilai_similarity

# ==========================================================
# VALIDASI
# ==========================================================

print()
print("Validasi Diagonal...")

diagonal = np.diag(distance_matrix)

print("Minimum Diagonal :", diagonal.min())
print("Maximum Diagonal :", diagonal.max())

idx = np.where(np.abs(diagonal - 0.0) > 1e-10)[0]

print("Jumlah Error :", len(idx))

if len(idx) > 0:

    print("Index Error :", idx[:20])

    for i in idx[:10]:
        print(
            f"Produk {i+1} = {diagonal[i]}"
        )

else:
    print("✓ Semua diagonal = 0")

print("Validasi Simetri...")

assert np.allclose(
    distance_matrix,
    distance_matrix.T
)

print("✓ Matrix simetris")  
print()
print("Validasi Similarity...")

diagonal_similarity = np.diag(similarity_matrix)

print("Minimum Similarity :", similarity_matrix.min())
print("Maximum Similarity :", similarity_matrix.max())

if np.allclose(diagonal_similarity, 1.0):
    print("✓ Semua diagonal similarity = 1")
else:
    print("✗ Ada diagonal yang bukan 1")

assert np.allclose(
    similarity_matrix,
    similarity_matrix.T
)

print("✓ Similarity matrix simetris")
# ==========================================================
# DATAFRAME HASIL
# ==========================================================

hasil_distance = pd.DataFrame(
    distance_matrix,
    index=df["product_name"],
    columns=df["product_name"]
)

hasil_similarity = pd.DataFrame(
    similarity_matrix,
    index=df["product_name"],
    columns=df["product_name"]
)
# ==========================================================
# SIMPAN
# ==========================================================

output_distance = os.path.join(
    OUTPUT_FOLDER,
    "19_Euclidean_Distance.xlsx"
)

hasil_distance.to_excel(output_distance)

output_similarity = os.path.join(
    OUTPUT_FOLDER,
    "19_Euclidean_Similarity.xlsx"
)

hasil_similarity.to_excel(output_similarity)
jumlah_pasangan = (jumlah_produk * (jumlah_produk - 1)) // 2

print()
print("Jumlah Pasangan :", jumlah_pasangan)
# ==========================================================
# STATISTIK
# ==========================================================

mask = np.triu(
    np.ones_like(distance_matrix, dtype=bool),
    k=1
)

nilai = distance_matrix[mask]

print()
print("="*70)
print("STATISTIK")
print("="*70)

print(f"Minimum            : {nilai.min():.6f}")
print(f"Maksimum           : {nilai.max():.6f}")
print(f"Rata-rata          : {nilai.mean():.6f}")
print(f"Median             : {np.median(nilai):.6f}")
print(f"Standar Deviasi    : {nilai.std():.6f}")

print()
print("="*70)
print("SELESAI")
print("="*70)

print("Ukuran Matrix :", distance_matrix.shape)
print("Distance      :", output_distance)
print("Similarity    :", output_similarity)
print(f"Jumlah Nilai      : {len(nilai)}")