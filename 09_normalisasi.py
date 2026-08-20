import os
import pandas as pd

# ==========================================================
# KONFIGURASI
# ==========================================================

INPUT_FILE = "dataset_clean.xlsx"
OUTPUT_FOLDER = "output"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

print("="*70)
print("MIN-MAX NORMALIZATION")
print("="*70)

# ==========================================================
# MEMBACA DATA
# ==========================================================

df = pd.read_excel(INPUT_FILE)

print(f"Jumlah Produk : {len(df)}")


# ==========================================================
# NORMALISASI PRICE
# ==========================================================

print("\n[1/3] Normalisasi Price...")

price_min = df["price"].min()
price_max = df["price"].max()

df["price_normalisasi"] = (
    (df["price"] - price_min) /
    (price_max - price_min)
)

print("✓ Price selesai")

# ==========================================================
# SIMPAN HASIL
# ==========================================================

hasil = df[[
    "price",
    "price_normalisasi"
]]

hasil.index = df.index + 1
hasil.index.name = "id_produk"

# ==========================================================
# VALIDASI HASIL NORMALISASI
# ==========================================================

assert len(df) == len(hasil)

if hasil.isnull().sum().sum() > 0:
    raise ValueError("Masih terdapat nilai NaN")

# ==========================================================
# SIMPAN HASIL
# ==========================================================

hasil.reset_index().to_excel(
    os.path.join(
        OUTPUT_FOLDER,
        "13_Normalisasi.xlsx"
    ),
    index=False
)
# ==========================================================
# STATISTIK
# ==========================================================

print("\n[2/3] Membuat Statistik...")

statistik = pd.DataFrame({

    "Atribut":[
        "Price"
    ],

    "Minimum":[
        price_min
    ],

    "Maximum":[
        price_max
    ]

})

statistik.to_excel(

    os.path.join(
        OUTPUT_FOLDER,
        "14_Statistik_Normalisasi.xlsx"
    ),

    index=False

)

# ==========================================================
# VALIDASI
# ==========================================================

print("\n[3/3] Validasi...")

print("Price Min  :", df["price_normalisasi"].min())
print("Price Max  :", df["price_normalisasi"].max())

print("\nSEMUA FILE BERHASIL DIBUAT")

print("="*70)
print("NORMALISASI SELESAI")
print("="*70)