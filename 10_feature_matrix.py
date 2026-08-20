import os
import pandas as pd

# ==========================================================
# KONFIGURASI
# ==========================================================

DATASET_FILE = "dataset_clean.xlsx"

TFIDF_FILE = "output/09_TF_IDF_Matrix.xlsx"
ONEHOT_FILE = "output/11_OneHot.xlsx"
NORMAL_FILE = "output/13_Normalisasi.xlsx"

OUTPUT_FOLDER = "output"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

print("="*70)
print("PEMBENTUKAN FEATURE MATRIX")
print("="*70)
# ==========================================================
# HAPUS FILE OUTPUT LAMA
# ==========================================================

print("\nMenghapus file output lama...")

file_lama = [
    "15_Feature_Matrix.xlsx",
    "16_Statistik_Feature_Matrix.xlsx"
]

for nama_file in file_lama:
    path_file = os.path.join(OUTPUT_FOLDER, nama_file)

    if os.path.exists(path_file):
        os.remove(path_file)
        print(f"✓ {nama_file} dihapus")
    else:
        print(f"- {nama_file} tidak ditemukan")

print("✓ Pembersihan file selesai")
# ==========================================================
# MEMBACA DATA
# ==========================================================

print("\n[1/5] Membaca File...")

dataset = pd.read_excel(DATASET_FILE)

tfidf = pd.read_excel(TFIDF_FILE)

onehot = pd.read_excel(ONEHOT_FILE)
normal = pd.read_excel(NORMAL_FILE)

dataset = dataset.reset_index(drop=True)
tfidf = tfidf.reset_index(drop=True)
onehot = onehot.reset_index(drop=True)
normal = normal.reset_index(drop=True)

print("\n" + "=" * 70)
print("VALIDASI DATA")
print("=" * 70)

print(f"Dataset     : {len(dataset)}")
print(f"TF-IDF      : {len(tfidf)}")
print(f"One-Hot     : {len(onehot)}")
print(f"Normalisasi : {len(normal)}")

assert len(dataset) == len(tfidf)
assert len(dataset) == len(onehot)
assert len(dataset) == len(normal)

print("\n✓ Jumlah data konsisten")

# ==========================================================
# HAPUS KOLOM INDEX EXCEL
# ==========================================================

for df in (tfidf, onehot, normal):
    df.drop(
        columns=["Unnamed: 0"],
        errors="ignore",
        inplace=True
    )

# Hapus ID produk dari feature
tfidf.drop(
    columns=["id_produk"],
    errors="ignore",
    inplace=True
)
# ==========================================================
# IDENTITAS PRODUK
# ==========================================================

print("\n[2/5] Menyiapkan Identitas Produk...")

identitas = dataset[[
    "product_name",
    "brand",
    "flavor",
    "volume"
]].copy()

print("✓ Identitas berhasil")

# ==========================================================
# FITUR NUMERIK
# ==========================================================

print("\n[3/5] Menggabungkan Feature...")

normal = normal[
    [
        "price_normalisasi"
    ]
]
tfidf = tfidf.astype(float)
onehot = onehot.astype(int)
normal = normal.astype(float)
assert len(identitas) == len(tfidf)
assert len(identitas) == len(onehot)
assert len(identitas) == len(normal)
feature_matrix = pd.concat(
    [
        identitas,
        tfidf,
        onehot,
        normal
    ],
    axis=1
)
if feature_matrix.isnull().sum().sum() > 0:
    print("\nMasih ada nilai kosong")
    print(feature_matrix.isnull().sum()[feature_matrix.isnull().sum() > 0])
    raise ValueError("Feature Matrix mengandung NaN")
assert feature_matrix.shape[0] == len(dataset)
assert list(feature_matrix.index) == list(range(len(feature_matrix)))
print("✓ Feature Matrix selesai")
print(f"Ukuran Matrix : {feature_matrix.shape}")

duplikat = feature_matrix.columns[feature_matrix.columns.duplicated()]

if len(duplikat) > 0:
    print("\nKolom Duplikat")
    print(duplikat.tolist())
    raise ValueError("Masih ada nama kolom yang sama")
# ==========================================================
# SIMPAN
# ==========================================================

feature_matrix.to_excel(
    os.path.join(
        OUTPUT_FOLDER,
        "15_Feature_Matrix.xlsx"
    ),
    index=False
)

print("✓ Feature Matrix disimpan")

# ==========================================================
# STATISTIK
# ==========================================================

print("\n[4/5] Membuat Statistik...")

statistik = pd.DataFrame({

    "Komponen":[
        "Jumlah Produk",
        "Kolom Identitas",
        "Fitur TF-IDF",
        "Fitur One-Hot",
        "Fitur Numerik",
        "Total Kolom"
    ],

    "Nilai":[
        len(feature_matrix),
        identitas.shape[1],
        tfidf.shape[1],
        onehot.shape[1],
        normal.shape[1],
        feature_matrix.shape[1]
    ]

})

statistik.to_excel(
    os.path.join(
        OUTPUT_FOLDER,
        "16_Statistik_Feature_Matrix.xlsx"
    ),
    index=False
)

print("✓ Statistik selesai")

# ==========================================================
# VALIDASI
# ==========================================================

print("\n[5/5] Validasi")

print()

print(feature_matrix.head(3))

print()

print("Jumlah Produk :", feature_matrix.shape[0])
print("Jumlah Kolom  :", feature_matrix.shape[1])
print("Jumlah Feature :", feature_matrix.shape[1] - 4)
print("TF-IDF Feature :", tfidf.shape[1])
print("One-Hot Feature :", onehot.shape[1])
print("Numerik Feature :", normal.shape[1])

print("\n4 Kolom Pertama")
print(feature_matrix.columns[:4].tolist())

print("\nKolom Terakhir")
print(feature_matrix.columns[-1:].tolist())

print("\n" + "="*70)
print("RINGKASAN FEATURE MATRIX")
print("="*70)

print(f"Identitas        : {identitas.shape[1]}")
print(f"TF-IDF           : {tfidf.shape[1]}")
print(f"One-Hot          : {onehot.shape[1]}")
print(f"Price            : {normal.shape[1]}")
print("-"*70)
print(f"Total Kolom      : {feature_matrix.shape[1]}")
print(f"Total Produk     : {feature_matrix.shape[0]}")

print("="*70)
print("FEATURE MATRIX BERHASIL DIBUAT")
print("="*70)
print("\nJumlah Kolom TF-IDF   :", tfidf.shape[1])
print("Jumlah Kolom One-Hot  :", onehot.shape[1])
print("Jumlah Kolom Numerik  :", normal.shape[1])
print("="*70)
print("VALIDASI FEATURE MATRIX")
print("="*70)

print("Jumlah Kolom :", feature_matrix.shape[1])

print("\n10 Kolom Pertama")
print(feature_matrix.columns[:10].tolist())

print("\n15 Kolom Terakhir")
print(feature_matrix.columns[-15:].tolist())

print("\nApakah ada id_produk sebagai feature?")
print("id_produk" in feature_matrix.columns)

print("\nApakah ada Volume_30?")
print("Volume_30" in feature_matrix.columns)

print("Apakah ada Volume_60?")
print("Volume_60" in feature_matrix.columns)

print("\nApakah ada volume_normalisasi?")
print("volume_normalisasi" in feature_matrix.columns)

print("\nApakah ada price_normalisasi?")
print("price_normalisasi" in feature_matrix.columns)