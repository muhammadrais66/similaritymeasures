import os
import pandas as pd

# ==========================================================
# KONFIGURASI
# ==========================================================

INPUT_FOLDER = "output"
OUTPUT_FOLDER = "output"

TOKEN_FILE = os.path.join(INPUT_FOLDER, "01_Tokenisasi.xlsx")
VOCAB_FILE = os.path.join(INPUT_FOLDER, "05_Vocabulary.xlsx")

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

print("=" * 70)
print("PERHITUNGAN TERM FREQUENCY (TF)")
print("=" * 70)

# ==========================================================
# MEMBACA DATA
# ==========================================================

print("\n[0/3] Membaca File...")

token_df = pd.read_excel(TOKEN_FILE)
vocab_df = pd.read_excel(VOCAB_FILE)

print(f"Jumlah Produk     : {token_df['id_produk'].nunique()}")
print(f"Jumlah Vocabulary : {len(vocab_df)}")

# ==========================================================
# TF DETAIL
# ==========================================================

print("\n[1/3] Menghitung TF Detail...")

tf_detail = (
    token_df
    .groupby(["id_produk", "token"])
    .size()
    .reset_index(name="TF")
)

tf_detail = tf_detail.sort_values(
    by=["id_produk", "token"]
)

tf_detail.to_excel(
    os.path.join(
        OUTPUT_FOLDER,
        "05_TF_Detail.xlsx"
    ),
    index=False
)

print("✓ TF Detail selesai")

# ==========================================================
# TF MATRIX
# ==========================================================

print("\n[2/3] Membentuk TF Matrix...")

tf_matrix = tf_detail.pivot(
    index="id_produk",
    columns="token",
    values="TF"
)

tf_matrix = tf_matrix.fillna(0).astype(int)
tf_matrix.index.name = "id_produk"

tf_matrix.to_excel(
    os.path.join(
        OUTPUT_FOLDER,
        "06_TF_Matrix.xlsx"
    )
)

print("✓ TF Matrix selesai")

# ==========================================================
# VALIDASI
# ==========================================================

print("\n" + "=" * 70)
print("VALIDASI TF MATRIX")
print("=" * 70)

print("Jumlah Produk :", tf_matrix.shape[0])
print("Jumlah Token  :", tf_matrix.shape[1])

print("\nNama Index :")
print(tf_matrix.index.name)

print("\n5 Token Pertama")
print(tf_matrix.columns[:5].tolist())

print("\n5 Token Terakhir")
print(tf_matrix.columns[-5:].tolist())

# ==========================================================
# STATISTIK
# ==========================================================

print("\n[3/3] Membuat Statistik TF...")

statistik = pd.DataFrame({
    "Keterangan": [
        "Jumlah Produk",
        "Jumlah Vocabulary",
        "Jumlah Token",
        "Ukuran Matrix"
    ],
    "Nilai": [
        token_df["id_produk"].nunique(),
        len(vocab_df),
        len(token_df),
        f"{tf_matrix.shape[0]} x {tf_matrix.shape[1]}"
    ]
})

statistik.to_excel(
    os.path.join(
        OUTPUT_FOLDER,
        "07_Statistik_TF.xlsx"
    ),
    index=False
)

print("✓ Statistik selesai")

print("\nSEMUA FILE BERHASIL DIBUAT")

print("=" * 70)
print("PERHITUNGAN TF SELESAI")
print("=" * 70)