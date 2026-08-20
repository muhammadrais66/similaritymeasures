import os
import time
import pandas as pd
import numpy as np

start_time = time.time()

# ==========================================================
# FILE
# ==========================================================

INFO_FILE = r"C:\skripsi rais\perhitungan similarity\output\04_Informasi_Produk.xlsx"

GROUND_TRUTH_FILE = r"C:\skripsi rais\perhitungan similarity\hasil\22_Ground_Truth\01_Ground_Truth.xlsx"

COSINE_FILE = r"C:\skripsi rais\perhitungan similarity\hasil\17_Cosine_Similarity.xlsx"

JACCARD_FILE = r"C:\skripsi rais\perhitungan similarity\hasil\18_Jaccard_Similarity_Matrix.xlsx"

EUCLIDEAN_FILE = r"C:\skripsi rais\perhitungan similarity\hasil\19_Euclidean_Similarity.xlsx"

MANHATTAN_FILE = r"C:\skripsi rais\perhitungan similarity\hasil\20_Manhattan_Similarity.xlsx"

OUTPUT_FOLDER = r"C:\skripsi rais\perhitungan similarity\hasil\23_TopK"

os.makedirs(
    OUTPUT_FOLDER,
    exist_ok=True
)

OUTPUT_FILE = os.path.join(
    OUTPUT_FOLDER,
    "01_TopK_Recommendation.xlsx"
)

print()
print("="*70)
print("MENGHAPUS FILE HASIL LAMA")
print("="*70)

if os.path.exists(OUTPUT_FILE):

    os.remove(OUTPUT_FILE)

    print("Output lama dihapus")

else:

    print("Tidak ada output lama")

print()
print("="*70)
print("MEMBACA DATA")
print("="*70)

info = pd.read_excel(INFO_FILE)

ground_truth = pd.read_excel(GROUND_TRUTH_FILE)

cosine = pd.read_excel(
    COSINE_FILE,
    index_col=0
)

jaccard = pd.read_excel(
    JACCARD_FILE,
    index_col=0
)

euclidean = pd.read_excel(
    EUCLIDEAN_FILE,
    index_col=0
)

manhattan = pd.read_excel(
    MANHATTAN_FILE,
    index_col=0
)

print("Jumlah Produk :", len(info))
print("Data berhasil dibaca")

# ==========================================================
# PILIH PRODUK QUERY
# ==========================================================

print()
print("=" * 70)
print("PILIH PRODUK QUERY")
print("=" * 70)

keyword = input("Masukkan Nama Produk : ").strip().upper()

hasil = info[
    info["product_name"]
    .str.upper()
    .str.contains(keyword, na=False)
]

if hasil.empty:
    raise ValueError("Produk tidak ditemukan.")

hasil = hasil.reset_index()

print()

for i, row in hasil.iterrows():

    print(
        f"{i+1:>3}. "
        f"{row['product_name']} | "
        f"{row['brand']} | "
        f"{row['flavor']} | "
        f"{row['volume']} ml"
    )

pilih = int(
    input(f"\nPilih Produk (1-{len(hasil)}) : ")
) - 1

query_index = hasil.loc[pilih, "index"]

print()
print("=" * 70)
print("PRODUK DIPILIH")
print("=" * 70)

print("Nama   :", info.loc[query_index, "product_name"])
print("Brand  :", info.loc[query_index, "brand"])
print("Flavor :", info.loc[query_index, "flavor"])
print("Volume :", info.loc[query_index, "volume"])
print("Harga  :", info.loc[query_index, "price"])

print()
print("="*70)
print("TOP-K")
print("="*70)

K = 5

print("Top K =", K)

# ==========================================================
# FUNGSI TOP-K RECOMMENDATION
# ==========================================================

def ambil_topk(similarity_matrix, nama_metode, k=5):

    query_produk = info.loc[query_index, "product_name"]

    similarity = similarity_matrix.loc[query_produk].copy()

    similarity.drop(index=query_produk, inplace=True)

    topk = (
        similarity
        .sort_values(ascending=False)
        .head(k)
        .reset_index()
    )

    topk.columns = [
        "product_name",
        "Similarity"
    ]

    topk["Rank"] = np.arange(
        1,
        len(topk) + 1
    )

    topk["Metode"] = nama_metode

    topk = topk.merge(

        info,

        on="product_name",

        how="left"

    )

    topk = topk[
        [
            "Rank",
            "Metode",
            "id_produk",
            "product_name",
            "brand",
            "flavor",
            "volume",
            "price",
            "Similarity"
        ]
    ]

    return topk
# ==========================================================
# VALIDASI QUERY
# ==========================================================

print()
print("=" * 70)
print("VALIDASI QUERY")
print("=" * 70)

query_produk = info.loc[query_index, "product_name"]

print("Index Query :", query_index)
print("Produk Query:", query_produk)

print("\nContoh Index Matrix Cosine")
print(cosine.index[:5].tolist())

print("\nApakah produk ada di matrix?")
print(query_produk in cosine.index)
# ==========================================================
# TOP-K SEMUA METODE
# ==========================================================

print()
print("=" * 70)
print("TOP-K RECOMMENDATION")
print("=" * 70)

topk_cosine = ambil_topk(
    cosine,
    "Cosine Similarity",
    K
)

topk_jaccard = ambil_topk(
    jaccard,
    "Jaccard Similarity",
    K
)

topk_euclidean = ambil_topk(
    euclidean,
    "Euclidean Similarity",
    K
)

topk_manhattan = ambil_topk(
    manhattan,
    "Manhattan Similarity",
    K
)

print("\nCOSINE")
print(topk_cosine)

print("\nJACCARD")
print(topk_jaccard)

print("\nEUCLIDEAN")
print(topk_euclidean)

print("\nMANHATTAN")
print(topk_manhattan)

# ==========================================================
# SIMPAN KE EXCEL
# ==========================================================

print()
print("=" * 70)
print("MENYIMPAN HASIL")
print("=" * 70)

with pd.ExcelWriter(
    OUTPUT_FILE,
    engine="openpyxl"
) as writer:

    topk_cosine.to_excel(
        writer,
        sheet_name="Cosine",
        index=False
    )

    topk_jaccard.to_excel(
        writer,
        sheet_name="Jaccard",
        index=False
    )

    topk_euclidean.to_excel(
        writer,
        sheet_name="Euclidean",
        index=False
    )

    topk_manhattan.to_excel(
        writer,
        sheet_name="Manhattan",
        index=False
    )

print("Output :", OUTPUT_FILE)
# ==========================================================
# TAMBAHKAN GROUND TRUTH KE TOP-K
# ==========================================================

def tambah_ground_truth(topk):

    gt = ground_truth[
        [
            "id_produk",
            "Skor Relevansi",
            "Kategori"
        ]
    ]

    topk = topk.merge(

        gt,

        on="id_produk",

        how="left"

    )

    topk["Skor Relevansi"] = (
        topk["Skor Relevansi"]
        .fillna(0)
        .astype(int)
    )

    topk["Kategori"] = (
        topk["Kategori"]
        .fillna("Tidak Relevan")
    )

    return topk

# ==========================================================
# GABUNGKAN DENGAN GROUND TRUTH
# ==========================================================

topk_cosine = tambah_ground_truth(
    topk_cosine
)

topk_jaccard = tambah_ground_truth(
    topk_jaccard
)

topk_euclidean = tambah_ground_truth(
    topk_euclidean
)

topk_manhattan = tambah_ground_truth(
    topk_manhattan
)
# ==========================================================
# TAMPILKAN HASIL
# ==========================================================

print()
print("=" * 70)
print("TOP-K + GROUND TRUTH")
print("=" * 70)

print("\nCOSINE")
print(
    topk_cosine[
        [
            "Rank",
            "product_name",
            "Similarity",
            "Skor Relevansi",
            "Kategori"
        ]
    ]
)

print("\nJACCARD")
print(
    topk_jaccard[
        [
            "Rank",
            "product_name",
            "Similarity",
            "Skor Relevansi",
            "Kategori"
        ]
    ]
)

print("\nEUCLIDEAN")
print(
    topk_euclidean[
        [
            "Rank",
            "product_name",
            "Similarity",
            "Skor Relevansi",
            "Kategori"
        ]
    ]
)

print("\nMANHATTAN")
print(
    topk_manhattan[
        [
            "Rank",
            "product_name",
            "Similarity",
            "Skor Relevansi",
            "Kategori"
        ]
    ]
)

# ==========================================================
# UPDATE PENYIMPANAN EXCEL
# ==========================================================

with pd.ExcelWriter(
    OUTPUT_FILE,
    engine="openpyxl"
) as writer:

    topk_cosine.to_excel(
        writer,
        sheet_name="Cosine",
        index=False
    )

    topk_jaccard.to_excel(
        writer,
        sheet_name="Jaccard",
        index=False
    )

    topk_euclidean.to_excel(
        writer,
        sheet_name="Euclidean",
        index=False
    )

    topk_manhattan.to_excel(
        writer,
        sheet_name="Manhattan",
        index=False
    )

print()
print("=" * 70)
print("OUTPUT")
print("=" * 70)
print("File :", OUTPUT_FILE)