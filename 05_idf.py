import os
import math
import pandas as pd

# ==========================================================
# KONFIGURASI
# ==========================================================

INPUT_FILE = r"output\05_Document_Frequency.xlsx"

OUTPUT_FOLDER = "output"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ==========================================================
# HAPUS FILE OUTPUT LAMA
# ==========================================================

print("\nMenghapus file output lama...")

file_output = [

    "08_IDF.xlsx",

    "09_Statistik_IDF.xlsx",

    "10_Ranking_IDF.xlsx"

]

for file in file_output:

    path = os.path.join(OUTPUT_FOLDER, file)

    if os.path.exists(path):

        os.remove(path)

        print(f"✓ {file} dihapus")

print("✓ Pembersihan file output selesai")

# ==========================================================
# MEMBACA DF
# ==========================================================

print("="*70)
print("PERHITUNGAN INVERSE DOCUMENT FREQUENCY (IDF)")
print("="*70)

df = pd.read_excel(INPUT_FILE)
print("\nVALIDASI IDF")
print("=" * 70)

print("Jumlah Vocabulary :", len(df))
print("DF Maksimum       :", df["Document_Frequency"].max())
print("DF Minimum        :", df["Document_Frequency"].min())

# Membaca hasil tokenisasi untuk mengetahui jumlah dokumen
token_df = pd.read_excel(r"output\01_Tokenisasi.xlsx")

# ==========================================================
# JUMLAH DOKUMEN
# ==========================================================

N = token_df["id_produk"].nunique()

print(f"\nJumlah Dokumen (N) : {N}")
# Membaca hasil tokenisasi untuk mengetahui jumlah dokumen
token_df = pd.read_excel(r"output\01_Tokenisasi.xlsx")

# ==========================================================
# JUMLAH DOKUMEN
# ==========================================================

N = token_df["id_produk"].nunique()

print(f"\nJumlah Dokumen (N) : {N}")

# ==========================================================
# VALIDASI INPUT IDF
# ==========================================================

print("\n" + "=" * 70)
print("VALIDASI INPUT IDF")
print("=" * 70)

print("Jumlah Vocabulary :", len(df))
print("Jumlah Dokumen    :", N)
print("DF Maksimum       :", df["Document_Frequency"].max())
print("DF Minimum        :", df["Document_Frequency"].min())

# ==========================================================
# HITUNG IDF
# ==========================================================

print("\n[1/3] Menghitung IDF...")

df["IDF"] = df["Document_Frequency"].apply(
    lambda x: math.log(N/x)
)

print("✓ IDF selesai")
print("\n" + "=" * 70)
print("VALIDASI HASIL IDF")
print("=" * 70)

print("IDF Maksimum :", df["IDF"].max())
print("IDF Minimum  :", df["IDF"].min())
print("IDF Rata-rata:", df["IDF"].mean())

# ==========================================================
# SIMPAN HASIL
# ==========================================================

df.to_excel(

    os.path.join(
        OUTPUT_FOLDER,
        "08_IDF.xlsx"
    ),

    index=False

)

# ==========================================================
# STATISTIK
# ==========================================================

print("\n[2/3] Membuat Statistik...")

statistik = pd.DataFrame({

    "Keterangan":[

        "Jumlah Vocabulary",
        "Jumlah Dokumen",

        "Nilai IDF Maksimum",

        "Nilai IDF Minimum",

        "Nilai IDF Rata-rata"

    ],

    "Nilai":[

        len(df),

        N,

        df["IDF"].max(),

        df["IDF"].min(),

        df["IDF"].mean()

    ]

})

statistik.to_excel(

    os.path.join(
        OUTPUT_FOLDER,
        "09_Statistik_IDF.xlsx"
    ),

    index=False

)

print("✓ Statistik selesai")

# ==========================================================
# TOP IDF
# ==========================================================

print("\n[3/3] Mengurutkan Nilai IDF...")

idf_rank = (

    df

    .sort_values(

        by="IDF",

        ascending=False

    )

)

idf_rank.to_excel(

    os.path.join(
        OUTPUT_FOLDER,
        "10_Ranking_IDF.xlsx"
    ),

    index=False

)

print("✓ Ranking selesai")

print("\nSEMUA FILE BERHASIL DIBUAT")

print("="*70)
print("PERHITUNGAN IDF SELESAI")
print("="*70)