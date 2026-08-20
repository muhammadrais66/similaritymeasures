import os
import pandas as pd

# ==========================================================
# KONFIGURASI
# ==========================================================

INPUT_FILE = "dataset_clean.xlsx"
OUTPUT_FOLDER = "output"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

print("=" * 70)
print("ONE-HOT ENCODING")
print("=" * 70)

# ==========================================================
# MEMBACA DATA
# ==========================================================

df = pd.read_excel(INPUT_FILE)

print(f"Jumlah Produk : {len(df)}")

# ==========================================================
# ONE-HOT ENCODING BRAND
# ==========================================================

print("\n[1/5] One-Hot Encoding Brand...")

brand_onehot = pd.get_dummies(
    df["brand"],
    prefix="Brand",
    dtype=int
)

print(f"Jumlah Fitur Brand : {brand_onehot.shape[1]}")

# ==========================================================
# ONE-HOT ENCODING FLAVOR
# ==========================================================

print("\n[2/5] One-Hot Encoding Flavor...")

flavor_onehot = pd.get_dummies(
    df["flavor"],
    prefix="Flavor",
    dtype=int
)
# ==========================================================
# ONE-HOT ENCODING VOLUME
# ==========================================================

print("\n[3/5] One-Hot Encoding Volume...")

brand_volume = (
    df["volume"]
    .astype(str)
    .str.upper()
    .str.replace(" ", "", regex=False)
)

volume_onehot = pd.get_dummies(
    brand_volume,
    prefix="Volume",
    dtype=int
)
print("\nKategori Volume :")
print(sorted(brand_volume.unique()))
print(f"Jumlah Fitur Volume : {volume_onehot.shape[1]}")

print(f"Jumlah Fitur Flavor : {flavor_onehot.shape[1]}")

# ==========================================================
# GABUNGKAN
# ==========================================================

print("\n[4/5] Menggabungkan Hasil...")

onehot = pd.concat(
    [
        brand_onehot,
        flavor_onehot,
        volume_onehot
    ],
    axis=1
)

# ==========================================================
# VALIDASI HASIL ONE-HOT
# ==========================================================

# Validasi jumlah baris
assert len(onehot) == len(df)

# Cek kolom duplikat
duplikat = onehot.columns[onehot.columns.duplicated()]

if len(duplikat) > 0:
    print("\nKolom Duplikat :")
    print(duplikat.tolist())
    raise ValueError("Masih ada nama kolom yang sama")

# Tampilkan ukuran hasil
print()
print("Ukuran One-Hot :", onehot.shape)

# ==========================================================
# SIMPAN
# ==========================================================

onehot.to_excel(
    os.path.join(
        OUTPUT_FOLDER,
        "11_OneHot.xlsx"
    ),
    index=False
)

# ==========================================================
# STATISTIK
# ==========================================================

print("\n[5/5] Membuat Statistik...")

statistik = pd.DataFrame({

    "Keterangan":[
    "Jumlah Produk",
    "Jumlah Brand",
    "Jumlah Flavor",
    "Jumlah Volume",
    "Total Fitur One-Hot"
],

   "Nilai":[
    len(df),
    brand_onehot.shape[1],
    flavor_onehot.shape[1],
    volume_onehot.shape[1],
    onehot.shape[1]
]
})

statistik.to_excel(
    os.path.join(
        OUTPUT_FOLDER,
        "12_Statistik_OneHot.xlsx"
    ),
    index=False
)

print("✓ One-Hot Encoding selesai")

print("=" * 70)
print("SELESAI")
print("=" * 70)