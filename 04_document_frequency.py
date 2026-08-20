import os
import pandas as pd

# ==========================================================
# KONFIGURASI
# ==========================================================

TOKEN_FILE = r"output\01_Tokenisasi.xlsx"
OUTPUT_FOLDER = "output"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ==========================================================
# HAPUS FILE OUTPUT LAMA
# ==========================================================

print("\nMenghapus file output lama...")

file_output = [

    "05_Document_Frequency.xlsx",

    "06_Statistik_DF.xlsx",

    "07_Top_DF.xlsx"

]

for file in file_output:

    path = os.path.join(OUTPUT_FOLDER, file)

    if os.path.exists(path):

        os.remove(path)

        print(f"✓ {file} dihapus")

print("✓ Pembersihan file output selesai")
print("="*70)
print("PERHITUNGAN DOCUMENT FREQUENCY (DF)")
print("="*70)

# ==========================================================
# MEMBACA DATA
# ==========================================================

token_df = pd.read_excel(TOKEN_FILE)

print(f"Jumlah Token : {len(token_df)}")

# ==========================================================
# MENGHITUNG DF
# ==========================================================

print("\n[1/3] Menghitung Document Frequency...")

df_result = (
    token_df
    .groupby("token")["id_produk"]
    .nunique()
    .reset_index()
)

df_result.columns = ["Token", "Document_Frequency"]

df_result = df_result.sort_values("Token").reset_index(drop=True)

df_result.insert(0, "ID", range(1, len(df_result)+1))

print("✓ DF selesai")

# ==========================================================
# SIMPAN DF
# ==========================================================

df_result.to_excel(
    os.path.join(
        OUTPUT_FOLDER,
        "05_Document_Frequency.xlsx"
    ),
    index=False
)

# ==========================================================
# STATISTIK
# ==========================================================

print("\n[2/3] Membuat Statistik...")

statistik = pd.DataFrame({

    "Keterangan":[
        "Jumlah Token Unik",
        "Jumlah Dokumen",
        "DF Maksimum",
        "DF Minimum"
    ],

    "Nilai":[
        len(df_result),
        token_df["id_produk"].nunique(),
        df_result["Document_Frequency"].max(),
        df_result["Document_Frequency"].min()
    ]

})

statistik.to_excel(
    os.path.join(
        OUTPUT_FOLDER,
        "06_Statistik_DF.xlsx"
    ),
    index=False
)

print("✓ Statistik selesai")

# ==========================================================
# TOP DF
# ==========================================================

print("\n[3/3] Menentukan Token Terbanyak...")

top_df = (
    df_result
    .sort_values(
        by="Document_Frequency",
        ascending=False
    )
)

top_df.to_excel(
    os.path.join(
        OUTPUT_FOLDER,
        "07_Top_DF.xlsx"
    ),
    index=False
)

print("✓ Top DF selesai")

print("\nSemua file berhasil dibuat.")
print("="*70)
print("DOCUMENT FREQUENCY SELESAI")
print("="*70)