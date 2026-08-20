import os
import pandas as pd

# ==========================================================
# KONFIGURASI
# ==========================================================

INPUT_FILE = r"output\01_Tokenisasi.xlsx"

OUTPUT_FOLDER = "output"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ==========================================================
# HAPUS FILE OUTPUT LAMA
# ==========================================================

print("\nMenghapus file output lama...")

file_output = [

    "05_Vocabulary.xlsx",

    "06_Statistik_Vocabulary.xlsx",

    "07_Top_Token.xlsx"

]

for file in file_output:

    path = os.path.join(OUTPUT_FOLDER, file)

    if os.path.exists(path):

        os.remove(path)

print("✓ File output lama berhasil dihapus")


print("="*70)
print("PEMBENTUKAN VOCABULARY")
print("="*70)

# ==========================================================
# MEMBACA TOKENISASI
# ==========================================================

token_df = pd.read_excel(INPUT_FILE)

print(f"\nJumlah Token : {len(token_df)}")

# ==========================================================
# MEMBENTUK VOCABULARY
# ==========================================================

print("\n[1/3] Membentuk Vocabulary...")

vocabulary = (

    token_df

    .groupby("token")

    .agg(

        Frekuensi=("token","count"),

        Document_Frequency=("id_produk","nunique")

    )

    .reset_index()

)

# Urutkan berdasarkan nama token

vocabulary = vocabulary.sort_values("token")

# Tambahkan ID

vocabulary.insert(

    0,

    "ID",

    range(1,len(vocabulary)+1)

)

print("✓ Vocabulary selesai")

# ==========================================================
# MENYIMPAN
# ==========================================================

vocabulary.to_excel(

    os.path.join(

        OUTPUT_FOLDER,

        "05_Vocabulary.xlsx"

    ),

    index=False

)

# ==========================================================
# STATISTIK
# ==========================================================

print("\n[2/3] Membuat Statistik...")

statistik = pd.DataFrame({

    "Keterangan":[

        "Jumlah Token",

        "Jumlah Vocabulary"

    ],

    "Nilai":[

        len(token_df),

        len(vocabulary)

    ]

})

statistik.to_excel(

    os.path.join(

        OUTPUT_FOLDER,

        "06_Statistik_Vocabulary.xlsx"

    ),

    index=False

)

print("✓ Statistik selesai")

# ==========================================================
# TOP TOKEN
# ==========================================================

print("\n[3/3] Menyimpan Top Token...")

top_token = (

    vocabulary

    .sort_values(

        by="Frekuensi",

        ascending=False

    )

    .head(50)

)

top_token.to_excel(

    os.path.join(

        OUTPUT_FOLDER,

        "07_Top_Token.xlsx"

    ),

    index=False

)

print("✓ Top Token selesai")

print("\nSemua file berhasil dibuat.")

print("="*70)
print("VOCABULARY SELESAI")
print("="*70)