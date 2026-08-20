import pandas as pd
import numpy as np
from sklearn.metrics import pairwise_distances
import os


# ==========================================================
# PATH
# ==========================================================

BASE_FOLDER = r"C:\skripsi rais\perhitungan similarity"

INPUT_FILE = os.path.join(
    BASE_FOLDER,
    "output",
    "17_Jaccard_Feature_Matrix.xlsx"
)

OUTPUT_FOLDER = os.path.join(
    BASE_FOLDER,
    "hasil"
)

os.makedirs(
    OUTPUT_FOLDER,
    exist_ok=True
)


OUTPUT_FILE = os.path.join(
    OUTPUT_FOLDER,
    "18_Jaccard_Similarity_Matrix.xlsx"
)


# ==========================================================
# HEADER
# ==========================================================

print("="*70)
print("IMPLEMENTASI JACCARD SIMILARITY")
print("="*70)


# ==========================================================
# MEMBACA FEATURE MATRIX
# ==========================================================

df = pd.read_excel(INPUT_FILE)


print("\nJumlah Produk :", len(df))
print("Jumlah Kolom  :", len(df.columns))


# ==========================================================
# SIMPAN IDENTITAS PRODUK
# ==========================================================

product_name = df["product_name"]


# ==========================================================
# AMBIL FEATURE SAJA
# ==========================================================

feature_df = df.drop(
    columns=["product_name"]
)


print("\nInformasi Feature")
print("-----------------")
print("Jumlah Produk :", feature_df.shape[0])
print("Jumlah Feature:", feature_df.shape[1])


# ==========================================================
# VALIDASI BINARY
# ==========================================================

print("\nValidasi Binary")

print(
    feature_df.stack().unique()
)


# ==========================================================
# PERHITUNGAN JACCARD
# ==========================================================

print("\nMenghitung Jaccard Similarity...")


binary_matrix = feature_df.to_numpy(dtype=bool)


jaccard_distance = pairwise_distances(
    binary_matrix,
    metric="jaccard"
)


jaccard_similarity = 1 - jaccard_distance


# ==========================================================
# MEMBUAT MATRIX
# ==========================================================

jaccard_matrix = pd.DataFrame(
    jaccard_similarity,
    index=product_name,
    columns=product_name
)


# ==========================================================
# STATISTIK
# ==========================================================

print("\nStatistik Jaccard")


upper_triangle = np.triu_indices(
    len(jaccard_matrix),
    k=1
)


values = jaccard_matrix.values[
    upper_triangle
]


print("Minimum :", values.min())
print("Maximum :", values.max())
print("Mean    :", values.mean())
print("Median  :", np.median(values))
print("Std     :", values.std())


# ==========================================================
# EXPORT
# ==========================================================

jaccard_matrix.to_excel(
    OUTPUT_FILE
)


print("\nFile berhasil dibuat:")
print(OUTPUT_FILE)

print("\nSELESAI")