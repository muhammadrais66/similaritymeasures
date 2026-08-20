import pandas as pd
import os


# ==========================================================
# PATH
# ==========================================================

BASE_FOLDER = r"C:\skripsi rais\perhitungan similarity"

INPUT_FILE = os.path.join(
    BASE_FOLDER,
    "output",
    "15_Feature_Matrix.xlsx"
)

OUTPUT_FILE = os.path.join(
    BASE_FOLDER,
    "output",
    "17_Jaccard_Feature_Matrix.xlsx"
)


# ==========================================================
# HEADER
# ==========================================================

print("="*70)
print("PEMBENTUKAN FEATURE MATRIX UNTUK JACCARD")
print("="*70)


# ==========================================================
# MEMBACA DATA
# ==========================================================

df = pd.read_excel(INPUT_FILE)


print("\nJumlah Produk :", len(df))
print("Jumlah Kolom  :", len(df.columns))


# ==========================================================
# SIMPAN IDENTITAS PRODUK
# ==========================================================

product_name = df["product_name"]


# ==========================================================
# SELEKSI FEATURE
# ==========================================================

print("\n[1] Seleksi Feature")


features = []


for col in df.columns:

    # Brand
    if col.startswith("Brand_"):
        features.append(col)

    # Flavor
    elif col.startswith("Flavor_"):
        features.append(col)

    # Volume
    elif col.startswith("Volume_"):
        features.append(col)

    # Token hasil TF-IDF
    elif col not in [
        "product_name",
        "brand",
        "flavor",
        "volume",
        "price_normalisasi"
    ]:
        features.append(col)


feature_df = df[features].copy()


print("Jumlah Feature Awal :", len(feature_df.columns))


# ==========================================================
# KATEGORI PRICE
# ==========================================================

print("\n[2] Membuat Kategori Harga")


def kategori_harga(x):

    if x <= 0.25:
        return "Price_SANGAT_RENDAH"

    elif x <= 0.50:
        return "Price_RENDAH"

    elif x <= 0.75:
        return "Price_SEDANG"

    else:
        return "Price_TINGGI"


price_category = df["price_normalisasi"].apply(
    kategori_harga
)


price_onehot = pd.get_dummies(
    price_category
)


price_onehot = price_onehot.astype(int)


print(price_onehot.head())


# ==========================================================
# GABUNG FEATURE
# ==========================================================

print("\n[3] Menggabungkan Feature")


jaccard_df = pd.concat(
    [
        feature_df,
        price_onehot
    ],
    axis=1
)


# ==========================================================
# UBAH MENJADI BINARY
# ==========================================================

print("\n[4] Konversi Binary")


jaccard_df = (
    jaccard_df
    .apply(pd.to_numeric, errors="coerce")
    .fillna(0)
)


jaccard_df = (
    jaccard_df > 0
).astype(int)


print(
    "Jumlah Produk :",
    jaccard_df.shape[0]
)

print(
    "Jumlah Feature:",
    jaccard_df.shape[1]
)


# ==========================================================
# TAMBAHKAN IDENTITAS
# ==========================================================

output_df = pd.concat(
    [
        product_name,
        jaccard_df
    ],
    axis=1
)


# ==========================================================
# EXPORT
# ==========================================================

output_df.to_excel(
    OUTPUT_FILE,
    index=False
)


print("\nFile berhasil dibuat:")
print(OUTPUT_FILE)

print("\nSELESAI")
print("\nVALIDASI NILAI FEATURE")

print(
    jaccard_df.stack().unique()
)