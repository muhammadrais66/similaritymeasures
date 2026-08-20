import os
import pandas as pd
import numpy as np


# ==========================================================
# 22_Ground_Truth_ALL_QUERY.py
#
# GROUND TRUTH UNTUK SELURUH PRODUK
#
# Dataset : 996 produk
#
# Setiap produk digunakan sebagai QUERY secara bergantian.
# Produk query dibandingkan dengan seluruh produk lain.
#
# ATRIBUT RELEVANSI:
#   Brand + Flavor + Volume
#
# Produk relevan = ketiga atribut sama.
# Product Name TIDAK digunakan untuk relevansi.
# Price TIDAK digunakan untuk relevansi.
#
# Produk query sendiri dikeluarkan.
#
# Output:
#   hasil\01_Ground_Truth.xlsx
#
# Sheet:
#   Ground_Truth
#   Ringkasan_Query
#   Statistik
#   Metadata
# ==========================================================


BASE_FOLDER = r"C:\skripsi rais\perhitungan similarity"

INFO_FILE = os.path.join(
    BASE_FOLDER,
    "output",
    "04_Informasi_Produk.xlsx"
)

OUTPUT_FOLDER = os.path.join(
    BASE_FOLDER,
    "hasil"
)

OUTPUT_FILE = os.path.join(
    OUTPUT_FOLDER,
    "01_Ground_Truth.xlsx"
)


# ==========================================================
# HAPUS FILE LAMA
# ==========================================================

print("\n" + "=" * 80)
print("MENGHAPUS GROUND TRUTH LAMA")
print("=" * 80)

if os.path.exists(OUTPUT_FILE):
    os.remove(OUTPUT_FILE)
    print("✓ 01_Ground_Truth.xlsx lama dihapus")
else:
    print("✓ Tidak ada Ground Truth lama")


# ==========================================================
# BACA DATA
# ==========================================================

print("\n" + "=" * 80)
print("MEMBACA DATA PRODUK")
print("=" * 80)

if not os.path.exists(INFO_FILE):
    raise FileNotFoundError(
        "File Informasi Produk tidak ditemukan:\n"
        + INFO_FILE
    )

info = pd.read_excel(INFO_FILE)

jumlah_produk = len(info)

print("Jumlah Produk :", jumlah_produk)


# ==========================================================
# VALIDASI
# ==========================================================

kolom_wajib = [
    "id_produk",
    "product_name",
    "brand",
    "flavor",
    "volume"
]

missing = [
    c for c in kolom_wajib
    if c not in info.columns
]

if missing:
    raise ValueError(
        "Kolom berikut tidak ditemukan:\n"
        + str(missing)
    )

if jumlah_produk < 2:
    raise ValueError(
        "Dataset minimal harus memiliki 2 produk."
    )


# ==========================================================
# NORMALISASI NILAI ATRIBUT
# ==========================================================

def norm(value):
    if pd.isna(value):
        return ""
    return str(value).strip().upper()


info["_brand"] = info["brand"].map(norm)
info["_flavor"] = info["flavor"].map(norm)
info["_volume"] = info["volume"].map(norm)


# ==========================================================
# VALIDASI ID
# ==========================================================

id_values = (
    info["id_produk"]
    .astype(str)
    .str.strip()
)

if id_values.duplicated().any():
    duplicate_ids = (
        id_values[id_values.duplicated()]
        .unique()
        .tolist()
    )

    raise ValueError(
        "Terdapat id_produk duplikat:\n"
        + str(duplicate_ids[:20])
    )


# ==========================================================
# MEMBENTUK GROUND TRUTH SELURUH QUERY
# ==========================================================
#
# Untuk setiap query:
#
#   Query A
#       ↓
#   dibandingkan dengan semua produk lain
#       ↓
#   Brand sama
#   Flavor sama
#   Volume sama
#       ↓
#   Relevan = 1
#
# Dengan 996 produk:
#
#   996 query
#   masing-masing 995 kandidat
#   = 991.020 pasangan query-kandidat
#
# File Ground Truth hanya menyimpan pasangan yang
# RELEVAN agar file Excel tidak membengkak.
# ==========================================================

print("\n" + "=" * 80)
print("MEMBENTUK GROUND TRUTH SELURUH QUERY")
print("=" * 80)

records = []
query_summary = []

for q_idx, query in info.iterrows():

    q_brand = query["_brand"]
    q_flavor = query["_flavor"]
    q_volume = query["_volume"]

    # Produk relevan:
    # Brand + Flavor + Volume semuanya sama
    mask = (
        (info["_brand"] == q_brand)
        &
        (info["_flavor"] == q_flavor)
        &
        (info["_volume"] == q_volume)
    )

    # Query sendiri dikeluarkan
    mask.iloc[q_idx] = False

    relevant_indices = np.flatnonzero(
        mask.to_numpy()
    )

    jumlah_relevan = len(
        relevant_indices
    )

    query_summary.append({

        "Query Index": q_idx,

        "Query ID": query["id_produk"],

        "Query Produk": query["product_name"],

        "Brand": query["brand"],

        "Flavor": query["flavor"],

        "Volume": query["volume"],

        "Jumlah Kandidat": jumlah_produk - 1,

        "Jumlah Relevan": jumlah_relevan,

        "Jumlah Tidak Relevan":
            (jumlah_produk - 1) - jumlah_relevan

    })

    for c_idx in relevant_indices:

        candidate = info.iloc[c_idx]

        records.append({

            "query_index": q_idx,

            "query_id": query["id_produk"],

            "query_product_name":
                query["product_name"],

            "candidate_index": int(c_idx),

            "candidate_id":
                candidate["id_produk"],

            "candidate_product_name":
                candidate["product_name"],

            "brand": candidate["brand"],

            "flavor": candidate["flavor"],

            "volume": candidate["volume"],

            "Brand Sama": 1,

            "Flavor Sama": 1,

            "Volume Sama": 1,

            "Skor Relevansi": 3,

            "Relevan": 1

        })


    if (
        q_idx + 1
    ) % 100 == 0:

        print(
            f"✓ Query diproses: "
            f"{q_idx + 1}/{jumlah_produk}"
        )


ground_truth_df = pd.DataFrame(
    records
)

query_summary_df = pd.DataFrame(
    query_summary
)


# ==========================================================
# STATISTIK
# ==========================================================

jumlah_query = len(
    query_summary_df
)

jumlah_relevan_pairs = len(
    ground_truth_df
)

total_pairs = (
    jumlah_produk
    *
    (jumlah_produk - 1)
)

jumlah_query_tanpa_relevan = (
    query_summary_df[
        query_summary_df["Jumlah Relevan"] == 0
    ].shape[0]
)

statistik_df = pd.DataFrame({

    "Parameter": [

        "Jumlah Produk",

        "Jumlah Query",

        "Kandidat per Query",

        "Total Pasangan Query-Kandidat",

        "Total Pasangan Relevan",

        "Query tanpa Produk Relevan",

        "Atribut Ground Truth",

        "Definisi Relevan"

    ],

    "Nilai": [

        jumlah_produk,

        jumlah_query,

        jumlah_produk - 1,

        total_pairs,

        jumlah_relevan_pairs,

        jumlah_query_tanpa_relevan,

        "Brand + Flavor + Volume",

        "Brand, Flavor, dan Volume sama"

    ]

})


# ==========================================================
# METADATA
# ==========================================================

metadata_df = pd.DataFrame({

    "Parameter": [

        "Nama Program",

        "Metode",

        "Jumlah Produk",

        "Jumlah Query",

        "Atribut Ground Truth",

        "Product Name",

        "Price",

        "Produk Query Sendiri"

    ],

    "Nilai": [

        "22_Ground_Truth_ALL_QUERY.py",

        "Content-Based Recommendation",

        jumlah_produk,

        jumlah_query,

        "Brand + Flavor + Volume",

        "Tidak digunakan sebagai penentu relevansi",

        "Tidak digunakan sebagai penentu relevansi",

        "Dikeluarkan"

    ]

})


# ==========================================================
# SIMPAN
# ==========================================================

os.makedirs(
    OUTPUT_FOLDER,
    exist_ok=True
)

print("\n" + "=" * 80)
print("MENYIMPAN GROUND TRUTH")
print("=" * 80)

with pd.ExcelWriter(
    OUTPUT_FILE,
    engine="openpyxl"
) as writer:

    ground_truth_df.to_excel(
        writer,
        sheet_name="Ground_Truth",
        index=False
    )

    query_summary_df.to_excel(
        writer,
        sheet_name="Ringkasan_Query",
        index=False
    )

    statistik_df.to_excel(
        writer,
        sheet_name="Statistik",
        index=False
    )

    metadata_df.to_excel(
        writer,
        sheet_name="Metadata",
        index=False
    )


# ==========================================================
# VALIDASI AKHIR
# ==========================================================

print("\n" + "=" * 80)
print("VALIDASI GROUND TRUTH")
print("=" * 80)

print(
    "Jumlah Produk          :",
    jumlah_produk
)

print(
    "Jumlah Query           :",
    jumlah_query
)

print(
    "Total Pasangan         :",
    total_pairs
)

print(
    "Pasangan Relevan       :",
    jumlah_relevan_pairs
)

print(
    "Query Tanpa Relevan    :",
    jumlah_query_tanpa_relevan
)

print(
    "Atribut                :",
    "Brand + Flavor + Volume"
)

print(
    "\n✓ Setiap produk menjadi query."
)

print(
    "✓ Produk query sendiri dikeluarkan."
)

print(
    "✓ Relevan hanya jika Brand + Flavor + Volume sama."
)

print(
    "✓ Ground Truth siap digunakan oleh 25_Evaluation_Method.py."
)

print(
    "\nOUTPUT:",
    OUTPUT_FILE
)