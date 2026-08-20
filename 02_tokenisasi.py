import os
import pandas as pd

# ==========================================================
# KONFIGURASI
# ==========================================================

INPUT_FILE = "dataset_clean.xlsx"

OUTPUT_FOLDER = "output"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ==========================================================
# HAPUS FILE OUTPUT LAMA
# ==========================================================

print("\nMenghapus file output lama...")

for file in os.listdir(OUTPUT_FOLDER):

    if file.endswith(".xlsx"):

        os.remove(os.path.join(OUTPUT_FOLDER, file))

print("✓ File output lama berhasil dihapus")

# ==========================================================
# MEMBACA DATASET
# ==========================================================

print("=" * 70)
print("TOKENISASI DATASET")
print("=" * 70)

df = pd.read_excel(INPUT_FILE)

print(f"\nJumlah Data : {len(df)}")

# ==========================================================
# TOKENISASI
# ==========================================================

print("\n[1/4] Melakukan Tokenisasi...")

hasil_token = []

for index, row in df.iterrows():

    # ------------------------
    # Product Name
    # ------------------------

    product_tokens = str(row["product_name"]).split()

    for i, token in enumerate(product_tokens, start=1):

        hasil_token.append({

            "id_produk": index + 1,
            "atribut": "product_name",
            "token_ke": i,
            "token": token

        })
# ==========================================================
# DATAFRAME TOKEN
# ==========================================================

token_df = pd.DataFrame(hasil_token)

token_df.to_excel(

    os.path.join(
        OUTPUT_FOLDER,
        "01_Tokenisasi.xlsx"
    ),

    index=False

)

# ==========================================================
# STATISTIK TOKEN
# ==========================================================

print("\n[2/4] Menghitung Statistik Token...")

statistik = token_df.groupby("atribut").size().reset_index()

statistik.columns = [

    "Atribut",
    "Jumlah Token"

]

total = statistik["Jumlah Token"].sum()

statistik.loc[len(statistik)] = [

    "TOTAL",
    total

]

statistik.to_excel(

    os.path.join(
        OUTPUT_FOLDER,
        "02_Statistik_Token.xlsx"
    ),

    index=False

)

print("✓ Statistik selesai")

# ==========================================================
# VOCABULARY SEMENTARA
# ==========================================================

print("\n[3/4] Membentuk Vocabulary...")

vocab = (

    token_df

    .groupby("token")

    .size()

    .reset_index(name="Frekuensi")

    .sort_values(

        by="Frekuensi",

        ascending=False

    )

)

vocab.insert(

    0,

    "ID",

    range(1, len(vocab) + 1)

)

vocab.to_excel(

    os.path.join(
        OUTPUT_FOLDER,
        "03_Vocabulary_Sementara.xlsx"
    ),

    index=False

)

print("✓ Vocabulary selesai")

# ==========================================================
# INFORMASI TOKEN PER PRODUK
# ==========================================================

print("\n[4/4] Menyimpan Informasi Produk...")

info_produk = []

for index, row in df.iterrows():

    info_produk.append({

        "id_produk": index + 1,

        "product_name": row["product_name"],

        "brand": row["brand"],

        "flavor": row["flavor"],

        "volume": row["volume"],

        "price": row["price"],

        "jumlah_token_product":

            len(str(row["product_name"]).split()),

        "jumlah_token_brand":

            len(str(row["brand"]).split()),

        "jumlah_token_flavor":

            len(str(row["flavor"]).split())

    })

info_df = pd.DataFrame(info_produk)

info_df.to_excel(

    os.path.join(
        OUTPUT_FOLDER,
        "04_Informasi_Produk.xlsx"
    ),

    index=False

)

print("\n✓ Semua file berhasil dibuat")

print("=" * 70)
print("TOKENISASI SELESAI")
print("=" * 70)