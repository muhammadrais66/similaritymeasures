import os
import time

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

start_time = time.time()

# ==========================================================
# FOLDER
# ==========================================================

INFO_FILE = r"C:\skripsi rais\perhitungan similarity\output\04_Informasi_Produk.xlsx"

COSINE_FILE = r"C:\skripsi rais\perhitungan similarity\hasil\17_Cosine_Similarity.xlsx"

JACCARD_FILE = r"C:\skripsi rais\perhitungan similarity\hasil\18_Jaccard_Similarity_Matrix.xlsx"

EUCLIDEAN_FILE = r"C:\skripsi rais\perhitungan similarity\hasil\19_Euclidean_Similarity.xlsx"

MANHATTAN_FILE = r"C:\skripsi rais\perhitungan similarity\hasil\20_Manhattan_Similarity.xlsx"

OUTPUT_FOLDER = r"C:\skripsi rais\perhitungan similarity\hasil\21_Perbandingan_TopK"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ==========================================================
# OUTPUT LAMA TIDAK DIHAPUS DI AWAL PROGRAM
# ==========================================================
# File hasil akan ditimpa saat proses berhasil selesai.
# Ini mencegah grafik/runtime lama hilang jika program berhenti karena error.
# ==========================================================
# HAPUS FILE OUTPUT LAMA
# ==========================================================

print()
print("=" * 70)
print("MENGHAPUS FILE OUTPUT LAMA")
print("=" * 70)

for nama_file in os.listdir(OUTPUT_FOLDER):

    path_file = os.path.join(
        OUTPUT_FOLDER,
        nama_file
    )

    if os.path.isfile(path_file):

        try:
            os.remove(path_file)
            print(f"✓ Dihapus : {nama_file}")

        except PermissionError:
            print(f"✗ Tidak dapat dihapus (sedang digunakan) : {nama_file}")

        except Exception as e:
            print(f"✗ Gagal menghapus {nama_file} : {e}")

print("✓ Pembersihan file output selesai.")
# ==========================================================
# MEMBACA FILE
# ==========================================================

print()
print("=" * 70)
print("MEMBACA DATA")
print("=" * 70)

identitas = pd.read_excel(INFO_FILE)

cosine_df = pd.read_excel(
    COSINE_FILE,
    index_col=0
)

jaccard_df = pd.read_excel(
    JACCARD_FILE,
    index_col=0
)

euclidean_df = pd.read_excel(
    EUCLIDEAN_FILE,
    index_col=0
)

manhattan_df = pd.read_excel(
    MANHATTAN_FILE,
    index_col=0
)

cosine_matrix = cosine_df.to_numpy(dtype=float)
jaccard_matrix = jaccard_df.to_numpy(dtype=float)
euclidean_matrix = euclidean_df.to_numpy(dtype=float)
manhattan_matrix = manhattan_df.to_numpy(dtype=float)

print("✓ Semua file berhasil dibaca")

# ==========================================================
# VALIDASI MATRIX
# ==========================================================

print()
print("=" * 70)
print("VALIDASI MATRIX")
print("=" * 70)

jumlah_produk = len(identitas)

matrix_list = {

    "Cosine": cosine_matrix,
    "Jaccard": jaccard_matrix,
    "Euclidean": euclidean_matrix,
    "Manhattan": manhattan_matrix

}

for nama, matrix in matrix_list.items():

    print()

    print(nama)

    if matrix.shape[0] != jumlah_produk:

        raise ValueError(
            f"Jumlah produk {nama} tidak sama."
        )

    if matrix.shape[0] != matrix.shape[1]:

        raise ValueError(
            f"Matrix {nama} bukan matrix persegi."
        )

    if np.isnan(matrix).any():

        raise ValueError(
            f"Matrix {nama} mengandung NaN."
        )

    print("✓ Valid")
    print("Ukuran :", matrix.shape)

print()

print("Jumlah Produk :", jumlah_produk)

# ==========================================================
# PILIH PRODUK
# ==========================================================

print()
print("=" * 70)
print("PILIH PRODUK")
print("=" * 70)

print("1. Cari Nama Produk")
print("2. Cari Brand")
print("3. Cari Flavor")
print("4. Tampilkan Semua Produk")

while True:
    pilihan = input("\nPilih Menu (1-4): ").strip()

    if pilihan == "1":
        keyword = input("\nMasukkan Nama Produk : ").strip().upper()
        hasil = identitas[
            identitas["product_name"].astype(str).str.upper().str.contains(
                keyword, na=False
            )
        ].copy()
        break

    elif pilihan == "2":
        keyword = input("\nMasukkan Brand : ").strip().upper()
        hasil = identitas[
            identitas["brand"].astype(str).str.upper().str.contains(
                keyword, na=False
            )
        ].copy()
        break

    elif pilihan == "3":
        keyword = input("\nMasukkan Flavor : ").strip().upper()
        hasil = identitas[
            identitas["flavor"].astype(str).str.upper().str.contains(
                keyword, na=False
            )
        ].copy()
        break

    elif pilihan == "4":
        hasil = identitas.copy()
        break

    else:
        print("\nMenu tidak tersedia. Silakan pilih 1, 2, 3, atau 4.")

if hasil.empty:

    raise ValueError("Produk tidak ditemukan.")

hasil = hasil.reset_index()

print()
print("=" * 70)
print("HASIL PENCARIAN")
print("=" * 70)

for i, row in hasil.iterrows():

    print(
        f"{i+1:>3}. "
        f"{row['product_name']} | "
        f"{row['brand']} | "
        f"{row['flavor']} | "
        f"{row['volume']} ml"
    )

while True:
    try:
        pilih = int(
            input(f"\nPilih Produk (1-{len(hasil)}) : ")
        ) - 1

        if 0 <= pilih < len(hasil):
            break

        print("Pilihan tidak valid.")

    except ValueError:
        print("Input harus berupa angka.")

produk_index = hasil.loc[pilih, "index"]

print()

print("=" * 70)
print("PRODUK TERPILIH")
print("=" * 70)

print("Nama    :", identitas.loc[produk_index, "product_name"])
print("Brand   :", identitas.loc[produk_index, "brand"])
print("Flavor  :", identitas.loc[produk_index, "flavor"])
print("Volume  :", identitas.loc[produk_index, "volume"])
print("Harga   :", identitas.loc[produk_index, "price"])

print()

top_k = int(input("Masukkan jumlah Top-K : "))

if top_k < 1:

    raise ValueError("Top-K minimal 1.")
print()
print("=" * 70)
print("MENGAMBIL TOP-K COSINE")
print("=" * 70)

# Ambil similarity produk terpilih
cosine_similarity = cosine_matrix[produk_index].copy()

# Hilangkan similarity terhadap dirinya sendiri
cosine_similarity[produk_index] = -1

# Urutkan dari similarity terbesar
ranking_cosine = np.argsort(
    cosine_similarity
)[::-1]

# Ambil Top-K
ranking_cosine_top = ranking_cosine[:top_k]

topk_cosine = pd.DataFrame({

    "Ranking": range(1, top_k + 1),

    "Nama Produk":
        identitas.loc[
            ranking_cosine_top,
            "product_name"
        ].values,

    "Brand":
        identitas.loc[
            ranking_cosine_top,
            "brand"
        ].values,

    "Flavor":
        identitas.loc[
            ranking_cosine_top,
            "flavor"
        ].values,

    "Volume":
        identitas.loc[
            ranking_cosine_top,
            "volume"
        ].values,

    "Similarity":
        np.round(
            cosine_similarity[
                ranking_cosine_top
            ],
            6
        )

})

topk_cosine["Similarity (%)"] = (
    topk_cosine["Similarity"] * 100
).round(2)

print()
print(topk_cosine)

print()
print("Top-K Cosine berhasil dibuat.")
# ==========================================================
# AMBIL TOP-K JACCARD
# ==========================================================

print()
print("=" * 70)
print("MENGAMBIL TOP-K JACCARD")
print("=" * 70)

jaccard_similarity = jaccard_matrix[produk_index].copy()
jaccard_similarity[produk_index] = -1

ranking_jaccard = np.argsort(
    jaccard_similarity
)[::-1]

ranking_jaccard_top = ranking_jaccard[:top_k]

topk_jaccard = pd.DataFrame({

    "Ranking": range(1, top_k + 1),

    "Nama Produk":
        identitas.loc[
            ranking_jaccard_top,
            "product_name"
        ].values,

    "Brand":
        identitas.loc[
            ranking_jaccard_top,
            "brand"
        ].values,

    "Flavor":
        identitas.loc[
            ranking_jaccard_top,
            "flavor"
        ].values,

    "Volume":
        identitas.loc[
            ranking_jaccard_top,
            "volume"
        ].values,

    "Similarity":
        np.round(
            jaccard_similarity[
                ranking_jaccard_top
            ],
            6
        )

})

topk_jaccard["Similarity (%)"] = (
    topk_jaccard["Similarity"] * 100
).round(2)

print(topk_jaccard)

# ==========================================================
# AMBIL TOP-K EUCLIDEAN
# ==========================================================

print()
print("=" * 70)
print("MENGAMBIL TOP-K EUCLIDEAN")
print("=" * 70)

euclidean_similarity = euclidean_matrix[produk_index].copy()
euclidean_similarity[produk_index] = -1

ranking_euclidean = np.argsort(
    euclidean_similarity
)[::-1]

ranking_euclidean_top = ranking_euclidean[:top_k]

topk_euclidean = pd.DataFrame({

    "Ranking": range(1, top_k + 1),

    "Nama Produk":
        identitas.loc[
            ranking_euclidean_top,
            "product_name"
        ].values,

    "Brand":
        identitas.loc[
            ranking_euclidean_top,
            "brand"
        ].values,

    "Flavor":
        identitas.loc[
            ranking_euclidean_top,
            "flavor"
        ].values,

    "Volume":
        identitas.loc[
            ranking_euclidean_top,
            "volume"
        ].values,

    "Similarity":
        np.round(
            euclidean_similarity[
                ranking_euclidean_top
            ],
            6
        )

})

topk_euclidean["Similarity (%)"] = (
    topk_euclidean["Similarity"] * 100
).round(2)

print(topk_euclidean)

# ==========================================================
# AMBIL TOP-K MANHATTAN
# ==========================================================

print()
print("=" * 70)
print("MENGAMBIL TOP-K MANHATTAN")
print("=" * 70)

manhattan_similarity = manhattan_matrix[produk_index].copy()
manhattan_similarity[produk_index] = -1

ranking_manhattan = np.argsort(
    manhattan_similarity
)[::-1]

ranking_manhattan_top = ranking_manhattan[:top_k]

topk_manhattan = pd.DataFrame({

    "Ranking": range(1, top_k + 1),

    "Nama Produk":
        identitas.loc[
            ranking_manhattan_top,
            "product_name"
        ].values,

    "Brand":
        identitas.loc[
            ranking_manhattan_top,
            "brand"
        ].values,

    "Flavor":
        identitas.loc[
            ranking_manhattan_top,
            "flavor"
        ].values,

    "Volume":
        identitas.loc[
            ranking_manhattan_top,
            "volume"
        ].values,

    "Similarity":
        np.round(
            manhattan_similarity[
                ranking_manhattan_top
            ],
            6
        )

})

topk_manhattan["Similarity (%)"] = (
    topk_manhattan["Similarity"] * 100
).round(2)

print(topk_manhattan)
# ==========================================================
# MEMBUAT TABEL PERBANDINGAN TOP-K
# ==========================================================

print()
print("=" * 70)
print("MEMBUAT TABEL PERBANDINGAN TOP-K")
print("=" * 70)

perbandingan_df = pd.DataFrame({

    "Ranking":
        range(1, top_k + 1),

    # ============================
    # COSINE
    # ============================

    "Produk Cosine":
        topk_cosine["Nama Produk"],

    "Brand Cosine":
        topk_cosine["Brand"],

    "Flavor Cosine":
        topk_cosine["Flavor"],

    "Volume Cosine":
        topk_cosine["Volume"],

    "Similarity Cosine":
        np.round(
            topk_cosine["Similarity"],
            6
        ),

    # ============================
    # JACCARD
    # ============================

    "Produk Jaccard":
        topk_jaccard["Nama Produk"],

    "Brand Jaccard":
        topk_jaccard["Brand"],

    "Flavor Jaccard":
        topk_jaccard["Flavor"],

    "Volume Jaccard":
        topk_jaccard["Volume"],

    "Similarity Jaccard":
        np.round(
            topk_jaccard["Similarity"],
            6
        ),

    # ============================
    # EUCLIDEAN
    # ============================

    "Produk Euclidean":
        topk_euclidean["Nama Produk"],

    "Brand Euclidean":
        topk_euclidean["Brand"],

    "Flavor Euclidean":
        topk_euclidean["Flavor"],

    "Volume Euclidean":
        topk_euclidean["Volume"],

    "Similarity Euclidean":
        np.round(
            topk_euclidean["Similarity"],
            6
        ),

    # ============================
    # MANHATTAN
    # ============================

    "Produk Manhattan":
        topk_manhattan["Nama Produk"],

    "Brand Manhattan":
        topk_manhattan["Brand"],

    "Flavor Manhattan":
        topk_manhattan["Flavor"],

    "Volume Manhattan":
        topk_manhattan["Volume"],

    "Similarity Manhattan":
        np.round(
            topk_manhattan["Similarity"],
            6
        )

})

print()
print(perbandingan_df)

# ==========================================================
# PRODUK YANG MUNCUL PADA TOP-K
# ==========================================================

print()
print("=" * 70)
print("MENCARI PRODUK YANG SAMA")
print("=" * 70)

semua_produk = sorted(set(

    topk_cosine["Nama Produk"].tolist() +
    topk_jaccard["Nama Produk"].tolist() +
    topk_euclidean["Nama Produk"].tolist() +
    topk_manhattan["Nama Produk"].tolist()

))

produk_sama = []

for produk in semua_produk:

    ada_cosine = produk in topk_cosine["Nama Produk"].values
    ada_jaccard = produk in topk_jaccard["Nama Produk"].values
    ada_euclidean = produk in topk_euclidean["Nama Produk"].values
    ada_manhattan = produk in topk_manhattan["Nama Produk"].values

    jumlah = sum([
        ada_cosine,
        ada_jaccard,
        ada_euclidean,
        ada_manhattan
    ])

    persentase = round(
        jumlah / 4 * 100,
        2
    )

    if jumlah == 4:

        status = "Sangat Tinggi"

    elif jumlah == 3:

        status = "Tinggi"

    elif jumlah == 2:

        status = "Sedang"

    else:

        status = "Rendah"

    produk_sama.append({

        "Nama Produk": produk,

        "Cosine":
            "✓" if ada_cosine else "",

        "Jaccard":
            "✓" if ada_jaccard else "",

        "Euclidean":
            "✓" if ada_euclidean else "",

        "Manhattan":
            "✓" if ada_manhattan else "",

        "Jumlah Metode":
            jumlah,

        "Persentase (%)":
            persentase,

        "Status":
            status

    })

produk_sama_df = pd.DataFrame(
    produk_sama
)

produk_sama_df = produk_sama_df.sort_values(

    by=[
        "Jumlah Metode",
        "Nama Produk"
    ],

    ascending=[
        False,
        True
    ]

).reset_index(drop=True)

print()
print(produk_sama_df)

# ==========================================================
# STATISTIK PRODUK YANG SAMA
# ==========================================================

empat_metode = (
    produk_sama_df["Jumlah Metode"] == 4
).sum()

tiga_metode = (
    produk_sama_df["Jumlah Metode"] == 3
).sum()

dua_metode = (
    produk_sama_df["Jumlah Metode"] == 2
).sum()

satu_metode = (
    produk_sama_df["Jumlah Metode"] == 1
).sum()
# ==========================================================
# MEMBUAT RANKING LENGKAP
# ==========================================================

print()
print("=" * 70)
print("MEMBUAT RANKING LENGKAP")
print("=" * 70)

# -----------------------------
# Ranking Setiap Metode
# -----------------------------

ranking_cosine = pd.DataFrame({

    "id_produk": identitas["id_produk"],
    "Nama Produk": identitas["product_name"],
    "Brand": identitas["brand"],
    "Flavor": identitas["flavor"],
    "Volume": identitas["volume"],
    "Harga": identitas["price"],

    "Rank Cosine": pd.Series(
        cosine_similarity
    ).rank(
        ascending=False,
        method="min"
    ).astype(int),

    "Similarity Cosine": np.round(
        cosine_similarity,
        6
    )

})

ranking_jaccard = pd.DataFrame({

    "id_produk": identitas["id_produk"],

    "Rank Jaccard": pd.Series(
        jaccard_similarity
    ).rank(
        ascending=False,
        method="min"
    ).astype(int),

    "Similarity Jaccard": np.round(
        jaccard_similarity,
        6
    )

})

ranking_euclidean = pd.DataFrame({

    "id_produk": identitas["id_produk"],

    "Rank Euclidean": pd.Series(
        euclidean_similarity
    ).rank(
        ascending=False,
        method="min"
    ).astype(int),

    "Similarity Euclidean": np.round(
        euclidean_similarity,
        6
    )

})

ranking_manhattan = pd.DataFrame({

    "id_produk": identitas["id_produk"],

    "Rank Manhattan": pd.Series(
        manhattan_similarity
    ).rank(
        ascending=False,
        method="min"
    ).astype(int),

    "Similarity Manhattan": np.round(
        manhattan_similarity,
        6
    )

})

# -----------------------------
# Gabungkan Semua Ranking
# -----------------------------

ranking_lengkap_df = (
    ranking_cosine
    .merge(
        ranking_jaccard,
        on="id_produk"
    )
    .merge(
        ranking_euclidean,
        on="id_produk"
    )
    .merge(
        ranking_manhattan,
        on="id_produk"
    )
)
# Hapus produk yang sedang dipilih

# Hapus produk yang sedang dipilih

ranking_lengkap_df = ranking_lengkap_df[
    ranking_lengkap_df["id_produk"] !=
    identitas.loc[produk_index, "id_produk"]
]

ranking_lengkap_df = ranking_lengkap_df.sort_values(

    by="Rank Cosine"

).reset_index(drop=True)

ranking_lengkap_df = ranking_lengkap_df.drop(
    columns=["id_produk"]
)
ranking_lengkap_df = ranking_lengkap_df[[
    "Nama Produk",
    "Brand",
    "Flavor",
    "Volume",
    "Harga",

    "Rank Cosine",
    "Similarity Cosine",

    "Rank Jaccard",
    "Similarity Jaccard",

    "Rank Euclidean",
    "Similarity Euclidean",

    "Rank Manhattan",
    "Similarity Manhattan"
]]
print()

print(ranking_lengkap_df.head(10))


# ==========================================================
# ANALISIS WAKTU KOMPUTASI / RUNTIME
# ==========================================================

print()
print("=" * 70)
print("PENGUJIAN WAKTU KOMPUTASI SETIAP METODE")
print("=" * 70)

# Dataset aktual berjumlah 996 produk.
# Pengujian dilakukan pada 100, 200, ..., 900, dan seluruh dataset.
jumlah_uji = list(range(100, jumlah_produk, 100))
if jumlah_produk not in jumlah_uji:
    jumlah_uji.append(jumlah_produk)
jumlah_uji = sorted(set(jumlah_uji))

# Setiap titik pengujian diulang 30 kali, kemudian diambil rata-ratanya.
JUMLAH_PENGULANGAN = 30
hasil_runtime = []

def ukur_runtime(matrix, nama_metode, n_produk):
    """Mengukur waktu ranking Top-K dari matriks similarity yang sudah tersedia."""
    waktu = []

    for _ in range(JUMLAH_PENGULANGAN):
        mulai = time.perf_counter()

        similarity = matrix[produk_index, :n_produk].copy()

        # Hapus produk query dari kandidat jika indeksnya termasuk dalam subset.
        if produk_index < n_produk:
            similarity[produk_index] = -1

        ranking = np.argsort(similarity)[::-1]
        _ = ranking[:top_k]

        waktu.append(time.perf_counter() - mulai)

    hasil = float(np.mean(waktu))
    print(f"  {nama_metode:<10} | {n_produk:>4} produk | {hasil:.6f} detik")
    return hasil

for n_produk in jumlah_uji:
    print()
    print(f"Pengujian {n_produk} produk")

    hasil_runtime.append({
        "Jumlah Produk": n_produk,
        "Cosine (detik)": ukur_runtime(cosine_matrix, "Cosine", n_produk),
        "Jaccard (detik)": ukur_runtime(jaccard_matrix, "Jaccard", n_produk),
        "Euclidean (detik)": ukur_runtime(euclidean_matrix, "Euclidean", n_produk),
        "Manhattan (detik)": ukur_runtime(manhattan_matrix, "Manhattan", n_produk)
    })

runtime_df = pd.DataFrame(hasil_runtime)
runtime_df = runtime_df[[
    "Jumlah Produk",
    "Cosine (detik)",
    "Jaccard (detik)",
    "Euclidean (detik)",
    "Manhattan (detik)"
]]

# Validasi runtime agar grafik tidak dibuat dari data yang tidak lengkap.
assert runtime_df["Jumlah Produk"].tolist() == jumlah_uji
assert len(runtime_df) == len(jumlah_uji)
assert not runtime_df.iloc[:, 1:].isna().any().any()

print()
print("=" * 70)
print(f"HASIL RUNTIME - RATA-RATA {JUMLAH_PENGULANGAN} PENGULANGAN")
print("=" * 70)
print(runtime_df.to_string(index=False))

# ==========================================================
# SUMMARY PERBANDINGAN
# ==========================================================

end_time = time.time()
running_time = end_time - start_time

print()
print("=" * 70)
print("MEMBUAT SUMMARY PERBANDINGAN")
print("=" * 70)

jumlah_4 = empat_metode
jumlah_3 = tiga_metode
jumlah_2 = dua_metode
jumlah_1 = satu_metode

total_unik = len(produk_sama_df)

if total_unik > 0:

    persen_4 = round(jumlah_4 / total_unik * 100, 2)
    persen_3 = round(jumlah_3 / total_unik * 100, 2)
    persen_2 = round(jumlah_2 / total_unik * 100, 2)
    persen_1 = round(jumlah_1 / total_unik * 100, 2)

else:

    persen_4 = 0
    persen_3 = 0
    persen_2 = 0
    persen_1 = 0

summary_df = pd.DataFrame({

    "Parameter":[


        "Produk Dipilih",
        "Brand",
        "Flavor",
        "Volume",
        "Harga",

        "Jumlah Produk",
        "Jumlah Feature",
        "Top-K",
        "Produk Unik",

        "Top-1 Cosine",
        "Nilai Cosine",

        "Top-1 Jaccard",
        "Nilai Jaccard",

        "Top-1 Euclidean",
        "Nilai Euclidean",

        "Top-1 Manhattan",
        "Nilai Manhattan",

        "Muncul pada 4 Metode",
        "Muncul pada 3 Metode",
        "Muncul pada 2 Metode",
        "Muncul pada 1 Metode",

        "Persentase 4 Metode (%)",
        "Persentase 3 Metode (%)",
        "Persentase 2 Metode (%)",
        "Persentase 1 Metode (%)",

        "Running Time (detik)",

        "Runtime Cosine (100 Produk)",
        "Runtime Jaccard (100 Produk)",
        "Runtime Euclidean (100 Produk)",
        "Runtime Manhattan (100 Produk)",

        "Runtime Cosine (996 Produk)",
        "Runtime Jaccard (996 Produk)",
        "Runtime Euclidean (996 Produk)",
        "Runtime Manhattan (996 Produk)",

        "Kompleksitas"

    ],

    "Nilai":[

        identitas.loc[produk_index,"product_name"],
        identitas.loc[produk_index,"brand"],
        identitas.loc[produk_index,"flavor"],
        identitas.loc[produk_index,"volume"],
        identitas.loc[produk_index,"price"],

        jumlah_produk,
        769,
        top_k,
        len(produk_sama_df),

        topk_cosine.iloc[0]["Nama Produk"],
        topk_cosine.iloc[0]["Similarity"],

        topk_jaccard.iloc[0]["Nama Produk"],
        topk_jaccard.iloc[0]["Similarity"],

        topk_euclidean.iloc[0]["Nama Produk"],
        topk_euclidean.iloc[0]["Similarity"],

        topk_manhattan.iloc[0]["Nama Produk"],
        topk_manhattan.iloc[0]["Similarity"],

        empat_metode,
        tiga_metode,
        dua_metode,
        satu_metode,

        persen_4,
        persen_3,
        persen_2,
        persen_1,

        round(running_time,4),

        runtime_df.loc[runtime_df["Jumlah Produk"] == 100, "Cosine (detik)"].iloc[0],
        runtime_df.loc[runtime_df["Jumlah Produk"] == 100, "Jaccard (detik)"].iloc[0],
        runtime_df.loc[runtime_df["Jumlah Produk"] == 100, "Euclidean (detik)"].iloc[0],
        runtime_df.loc[runtime_df["Jumlah Produk"] == 100, "Manhattan (detik)"].iloc[0],

        runtime_df.iloc[-1]["Cosine (detik)"],
        runtime_df.iloc[-1]["Jaccard (detik)"],
        runtime_df.iloc[-1]["Euclidean (detik)"],
        runtime_df.iloc[-1]["Manhattan (detik)"],

        "O(n log n)"

    ]

})

print()
print(summary_df)
# ==========================================================
# ANALISIS STATISTIK SETIAP METODE
# ==========================================================

print()
print("=" * 70)
print("ANALISIS STATISTIK SETIAP METODE")
print("=" * 70)


def statistik_similarity(nilai):

    nilai = np.array(nilai)

    return {

        "Minimum": np.min(nilai),
        "Maksimum": np.max(nilai),
        "Mean": np.mean(nilai),
        "Median": np.median(nilai),
        "Std Dev": np.std(nilai),
        "Variance": np.var(nilai),

        "Q1": np.percentile(nilai,25),
        "Q3": np.percentile(nilai,75),

        "Jumlah > 0.75": np.sum(nilai >= 0.75),
        "Jumlah > 0.50": np.sum((nilai >= 0.50) & (nilai < 0.75)),
        "Jumlah > 0.25": np.sum((nilai >= 0.25) & (nilai < 0.50)),
        "Jumlah <=0.25": np.sum(nilai < 0.25)

    }


stat_cosine = statistik_similarity(cosine_similarity)
stat_jaccard = statistik_similarity(jaccard_similarity)
stat_euclidean = statistik_similarity(euclidean_similarity)
stat_manhattan = statistik_similarity(manhattan_similarity)


statistik_df = pd.DataFrame({

    "Parameter": list(stat_cosine.keys()),

    "Cosine": list(stat_cosine.values()),

    "Jaccard": list(stat_jaccard.values()),

    "Euclidean": list(stat_euclidean.values()),

    "Manhattan": list(stat_manhattan.values())

})

print()
print(statistik_df)
# ==========================================================
# PERINGKAT METODE
# ==========================================================

print()
print("=" * 70)
print("PERINGKAT METODE")
print("=" * 70)

ranking_metode = pd.DataFrame({

    "Metode": [
        "Cosine",
        "Jaccard",
        "Euclidean",
        "Manhattan"
    ],

    "Top-1 Similarity": [

        topk_cosine.iloc[0]["Similarity"],
        topk_jaccard.iloc[0]["Similarity"],
        topk_euclidean.iloc[0]["Similarity"],
        topk_manhattan.iloc[0]["Similarity"]

    ],

    "Rata-rata Similarity": [

        np.mean(topk_cosine["Similarity"]),
        np.mean(topk_jaccard["Similarity"]),
        np.mean(topk_euclidean["Similarity"]),
        np.mean(topk_manhattan["Similarity"])

    ]

})

ranking_metode["Ranking"] = (
    ranking_metode["Rata-rata Similarity"]
    .rank(
        ascending=False,
        method="min"
    )
    .astype(int)
)

ranking_metode = ranking_metode.sort_values(
    by="Ranking"
).reset_index(drop=True)

print()
print(ranking_metode)

# ==========================================================
# SKOR AKHIR METODE
# ==========================================================

print()
print("=" * 70)
print("SKOR AKHIR METODE")
print("=" * 70)

skor_metode = ranking_metode.copy()

skor_metode["Skor (%)"] = (
    skor_metode["Rata-rata Similarity"] /
    skor_metode["Rata-rata Similarity"].max()
    * 100
).round(2)

skor_metode["Kategori"] = np.where(

    skor_metode["Skor (%)"] >= 90,
    "Sangat Baik",

    np.where(

        skor_metode["Skor (%)"] >= 75,
        "Baik",

        np.where(

            skor_metode["Skor (%)"] >= 50,
            "Cukup",

            "Rendah"

        )

    )

)

print()
print(skor_metode)

# ==========================================================
# KESIMPULAN OTOMATIS
# ==========================================================

print()
print("=" * 70)
print("KESIMPULAN OTOMATIS")
print("=" * 70)

metode_terbaik = skor_metode.iloc[0]
metode_terendah = skor_metode.iloc[-1]

kesimpulan = []

kesimpulan.append(
    f"Produk yang dianalisis adalah {identitas.loc[produk_index,'product_name']}."
)

kesimpulan.append(
    f"Metode terbaik adalah {metode_terbaik['Metode']} "
    f"dengan rata-rata similarity "
    f"{metode_terbaik['Rata-rata Similarity']:.6f} "
    f"dan skor {metode_terbaik['Skor (%)']:.2f}%."
)

kesimpulan.append(
    f"Metode dengan performa terendah adalah "
    f"{metode_terendah['Metode']} "
    f"dengan rata-rata similarity "
    f"{metode_terendah['Rata-rata Similarity']:.6f}."
)

kesimpulan.append(
    f"Sebanyak {jumlah_4} produk muncul pada seluruh metode "
    f"(100% konsisten)."
)

kesimpulan.append(
    f"Top-{top_k} digunakan sebagai dasar evaluasi "
    f"keempat metode similarity."
)

for kalimat in kesimpulan:

    print("-", kalimat)

# ==========================================================
# MENYIMPAN KESIMPULAN
# ==========================================================

kesimpulan_file = os.path.join(
    OUTPUT_FOLDER,
    "04_Kesimpulan_Otomatis.txt"
)

with open(
    kesimpulan_file,
    "w",
    encoding="utf-8"
) as f:

    f.write("="*70 + "\n")
    f.write("KESIMPULAN PERBANDINGAN METODE\n")
    f.write("="*70 + "\n\n")

    for kalimat in kesimpulan:

        f.write(kalimat + "\n")
# ==========================================================
# MEMBUAT LAPORAN ANALISIS LENGKAP
# ==========================================================

print()
print("=" * 70)
print("MEMBUAT LAPORAN ANALISIS LENGKAP")
print("=" * 70)

laporan_file = os.path.join(
    OUTPUT_FOLDER,
    "06_Laporan_Analisis_Lengkap.txt"
)

with open(
    laporan_file,
    "w",
    encoding="utf-8"
) as f:

    f.write("=" * 80 + "\n")
    f.write("LAPORAN ANALISIS PERBANDINGAN METODE SIMILARITY\n")
    f.write("=" * 80 + "\n\n")

    # ======================================================
    # INFORMASI PRODUK
    # ======================================================

    f.write("1. INFORMASI PRODUK\n")
    f.write("-" * 80 + "\n")

    f.write(f"Nama Produk : {identitas.loc[produk_index,'product_name']}\n")
    f.write(f"Brand       : {identitas.loc[produk_index,'brand']}\n")
    f.write(f"Flavor      : {identitas.loc[produk_index,'flavor']}\n")
    f.write(f"Volume      : {identitas.loc[produk_index,'volume']} ml\n")
    f.write(f"Harga       : Rp {identitas.loc[produk_index,'price']:,}\n")

    f.write("\n")

    # ======================================================
    # RINGKASAN
    # ======================================================

    f.write("2. RINGKASAN ANALISIS\n")
    f.write("-" * 80 + "\n")

    for _, row in summary_df.iterrows():

        f.write(f"{row['Parameter']:<30} : {row['Nilai']}\n")

    f.write("\n")

    # ======================================================
    # STATISTIK
    # ======================================================

    f.write("3. STATISTIK SETIAP METODE\n")
    f.write("-" * 80 + "\n\n")

    f.write(
        statistik_df.to_string(index=False)
    )

    f.write("\n\n")

    # ======================================================
    # RANKING
    # ======================================================

    f.write("4. RANKING METODE\n")
    f.write("-" * 80 + "\n\n")

    f.write(
        ranking_metode.to_string(index=False)
    )

    f.write("\n\n")

    # ======================================================
    # SKOR
    # ======================================================

    f.write("5. SKOR METODE\n")
    f.write("-" * 80 + "\n\n")

    f.write(
        skor_metode.to_string(index=False)
    )

    f.write("\n\n")

    # ======================================================
    # PRODUK YANG SAMA
    # ======================================================

    f.write("6. PRODUK YANG MUNCUL PADA LEBIH DARI SATU METODE\n")
    f.write("-" * 80 + "\n\n")

    f.write(
        produk_sama_df.to_string(index=False)
    )

    f.write("\n\n")

    # ======================================================
    # TOP-K
    # ======================================================

    f.write("7. TOP-K PERBANDINGAN\n")
    f.write("-" * 80 + "\n\n")

    f.write(
        perbandingan_df.to_string(index=False)
    )

    f.write("\n\n")

    # ======================================================
    # KESIMPULAN
    # ======================================================

    f.write("8. KESIMPULAN\n")
    f.write("-" * 80 + "\n")

    for kalimat in kesimpulan:

        f.write("- " + kalimat + "\n")

print("Output :", laporan_file)
# ==========================================================
# INTERPRETASI PERBANDINGAN METODE
# ==========================================================

print()
print("=" * 70)
print("MEMBUAT INTERPRETASI")
print("=" * 70)

interpretasi = []

interpretasi.append("PERBANDINGAN TOP-K RECOMMENDATION")
interpretasi.append("=" * 70)
interpretasi.append("")

interpretasi.append("INFORMASI PRODUK")
interpretasi.append("-" * 70)
interpretasi.append(f"Nama Produk : {identitas.loc[produk_index,'product_name']}")
interpretasi.append(f"Brand       : {identitas.loc[produk_index,'brand']}")
interpretasi.append(f"Flavor      : {identitas.loc[produk_index,'flavor']}")
interpretasi.append(f"Volume      : {identitas.loc[produk_index,'volume']}")
interpretasi.append(f"Harga       : {identitas.loc[produk_index,'price']}")
interpretasi.append("")
interpretasi.append(f"Top-K Recommendation : {top_k}")
interpretasi.append("")

interpretasi.append("HASIL PERBANDINGAN")
interpretasi.append("-" * 70)

interpretasi.append(f"Jumlah produk unik                 : {total_unik}")
interpretasi.append(f"Muncul pada 4 metode               : {jumlah_4}")
interpretasi.append(f"Muncul pada 3 metode               : {jumlah_3}")
interpretasi.append(f"Muncul pada 2 metode               : {jumlah_2}")
interpretasi.append(f"Muncul pada 1 metode               : {jumlah_1}")
interpretasi.append("")

if jumlah_4 >= top_k // 2:

    interpretasi.append(
        "Sebagian besar rekomendasi konsisten pada seluruh metode similarity."
    )

elif jumlah_4 > 0:

    interpretasi.append(
        "Terdapat beberapa produk yang direkomendasikan oleh seluruh metode."
    )

else:

    interpretasi.append(
        "Tidak terdapat produk yang direkomendasikan oleh seluruh metode."
    )

interpretasi.append("")

interpretasi.append("TOP-K COSINE")
interpretasi.append("-" * 70)

for i in range(len(topk_cosine)):

    interpretasi.append(
        f"{i+1}. {topk_cosine.iloc[i]['Nama Produk']} "
        f"({topk_cosine.iloc[i]['Similarity']:.6f})"
    )

interpretasi.append("")
interpretasi.append("TOP-K JACCARD")
interpretasi.append("-" * 70)

for i in range(len(topk_jaccard)):

    interpretasi.append(
        f"{i+1}. {topk_jaccard.iloc[i]['Nama Produk']} "
        f"({topk_jaccard.iloc[i]['Similarity']:.6f})"
    )

interpretasi.append("")
interpretasi.append("TOP-K EUCLIDEAN")
interpretasi.append("-" * 70)

for i in range(len(topk_euclidean)):

    interpretasi.append(
        f"{i+1}. {topk_euclidean.iloc[i]['Nama Produk']} "
        f"({topk_euclidean.iloc[i]['Similarity']:.6f})"
    )

interpretasi.append("")
interpretasi.append("TOP-K MANHATTAN")
interpretasi.append("-" * 70)

for i in range(len(topk_manhattan)):

    interpretasi.append(
        f"{i+1}. {topk_manhattan.iloc[i]['Nama Produk']} "
        f"({topk_manhattan.iloc[i]['Similarity']:.6f})"
    )

interpretasi.append("")
interpretasi.append("KESIMPULAN")
interpretasi.append("-" * 70)

interpretasi.append(
    "Perbandingan empat metode similarity menunjukkan bahwa setiap metode menghasilkan urutan rekomendasi yang berbeda meskipun beberapa produk direkomendasikan secara bersamaan."
)

interpretasi.append(
    "Produk yang muncul pada lebih banyak metode menunjukkan tingkat konsistensi rekomendasi yang lebih tinggi."
)

interpretasi.append(
    f"Proses analisis selesai dalam {running_time:.4f} detik."
)

output_interpretasi = os.path.join(
    OUTPUT_FOLDER,
    "05_Interpretasi_Perbandingan.txt"
)

with open(
    output_interpretasi,
    "w",
    encoding="utf-8"
) as f:

    f.write("\n".join(interpretasi))

print("Output :", output_interpretasi)
# ==========================================================
# SIMPAN SEMUA HASIL KE SATU FILE EXCEL
# ==========================================================

print()
print("=" * 70)
print("MENYIMPAN HASIL ANALISIS")
print("=" * 70)

output_excel = os.path.join(
    OUTPUT_FOLDER,
    "01_Hasil_Perbandingan_TopK.xlsx"
)

with pd.ExcelWriter(
    output_excel,
    engine="openpyxl"
) as writer:

    # ======================================================
    # SHEET 1 : INFORMASI PRODUK
    # ======================================================

    informasi_df = identitas.loc[[produk_index]]

    informasi_df.to_excel(
        writer,
        sheet_name="Informasi_Produk",
        index=False
    )

    # ======================================================
    # SHEET 2 : TOP-K PERBANDINGAN
    # ======================================================

    perbandingan_df.to_excel(
        writer,
        sheet_name="TopK_Perbandingan",
        index=False
    )

    # ======================================================
    # SHEET 3 : PRODUK SAMA
    # ======================================================

    produk_sama_df.to_excel(
        writer,
        sheet_name="Produk_Sama",
        index=False
    )

    # ======================================================
    # SHEET 4 : RANKING LENGKAP
    # ======================================================

    ranking_lengkap_df.to_excel(
        writer,
        sheet_name="Ranking_Lengkap",
        index=False
    )

    # ======================================================
    # SHEET 5 : SUMMARY
    # ======================================================

    summary_df.to_excel(
        writer,
        sheet_name="Summary",
        index=False
    )
    # ======================================================
    # SHEET 6 : STATISTIK METODE
    # ======================================================

    statistik_df.to_excel(
        writer,
        sheet_name="Statistik_Metode",
        index=False
    )
    # ======================================================
    # SHEET 7 : RANKING METODE
    # ======================================================

    ranking_metode.to_excel(
        writer,
        sheet_name="Ranking_Metode",
        index=False
    )
    # ======================================================
    # SHEET 8 : SKOR METODE
    # ======================================================

    skor_metode.to_excel(
        writer,
        sheet_name="Skor_Metode",
        index=False
    )
    # ======================================================
    # SHEET 7 : METADATA
    # ======================================================

    metadata_df = pd.DataFrame({

        "Parameter":[
            "Nama Program",
            "Metode",
            "Jumlah Produk",
            "Jumlah Feature",
            "Top-K",
            "Running Time (detik)",
            "Kompleksitas",
            "File Cosine",
            "File Jaccard",
            "File Euclidean",
            "File Manhattan"
        ],

        "Nilai":[
            "21_Perbandingan_TopK.py",
            "Content-Based Recommendation",
            jumlah_produk,
            769,
            top_k,
            round(running_time,4),
            "O(n log n)",
            os.path.basename(COSINE_FILE),
            os.path.basename(JACCARD_FILE),
            os.path.basename(EUCLIDEAN_FILE),
            os.path.basename(MANHATTAN_FILE)
        ]

    })

    metadata_df.to_excel(
        writer,
        sheet_name="Metadata",
        index=False
    )

    # ======================================================
    # SHEET 8 : INTERPRETASI
    # ======================================================

    interpretasi_df = pd.DataFrame({

        "Interpretasi":[

            "Perbandingan empat metode similarity pada Content-Based Recommendation.",

            f"Produk yang dianalisis adalah {identitas.loc[produk_index,'product_name']}.",

            f"Metode Cosine menghasilkan Top-1 yaitu {topk_cosine.iloc[0]['Nama Produk']}.",

            f"Metode Jaccard menghasilkan Top-1 yaitu {topk_jaccard.iloc[0]['Nama Produk']}.",

            f"Metode Euclidean menghasilkan Top-1 yaitu {topk_euclidean.iloc[0]['Nama Produk']}.",

            f"Metode Manhattan menghasilkan Top-1 yaitu {topk_manhattan.iloc[0]['Nama Produk']}.",

            f"Terdapat {empat_metode} produk yang direkomendasikan oleh keempat metode.",

            f"Terdapat {tiga_metode} produk yang direkomendasikan oleh tiga metode.",

            f"Terdapat {dua_metode} produk yang direkomendasikan oleh dua metode.",

            f"Terdapat {satu_metode} produk yang direkomendasikan oleh satu metode.",

            "Semakin banyak metode yang menghasilkan rekomendasi yang sama, semakin tinggi konsistensi rekomendasi.",

            "Hasil ini menjadi dasar analisis perbandingan metode pada Bab IV."
        ]

    })

    interpretasi_df.to_excel(
        writer,
        sheet_name="Interpretasi",
        index=False
    )

    # ======================================================
    # SHEET : ANALISIS WAKTU KOMPUTASI
    # ======================================================

    runtime_df.to_excel(
        writer,
        sheet_name="Analisis_Waktu_Komputasi",
        index=False
    )

    # ======================================================
    # FORMAT EXCEL
    # ======================================================

    from openpyxl.styles import (
        Font,
        PatternFill,
        Alignment,
        Border,
        Side
    )
    from openpyxl.utils import get_column_letter

    header_fill = PatternFill(
        fill_type="solid",
        start_color="1F4E78",
        end_color="1F4E78"
    )

    header_font = Font(
        bold=True,
        color="FFFFFF",
        size=11
    )

    center = Alignment(
        horizontal="center",
        vertical="center"
    )

    left = Alignment(
        horizontal="left",
        vertical="center"
    )

    thin = Side(style="thin")

    border = Border(
        left=thin,
        right=thin,
        top=thin,
        bottom=thin
    )

    for ws in writer.book.worksheets:

        # ------------------------------------------
        # Freeze Header
        # ------------------------------------------

        ws.freeze_panes = "A2"

        # ------------------------------------------
        # Auto Filter
        # ------------------------------------------

        ws.auto_filter.ref = ws.dimensions

        # ------------------------------------------
        # Header
        # ------------------------------------------

        for cell in ws[1]:

            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = center
            cell.border = border

        # ------------------------------------------
        # Isi Data
        # ------------------------------------------

        for row in ws.iter_rows(min_row=2):

            for cell in row:

                cell.border = border

                if isinstance(cell.value, str):

                    cell.alignment = left

                else:

                    cell.alignment = center

                if isinstance(cell.value, float):

                    cell.number_format = "0.000000"

        # ------------------------------------------
        # Auto Width Kolom
        # ------------------------------------------

        for column in ws.columns:

            max_length = 0
            column_letter = get_column_letter(column[0].column)

            for cell in column:

                try:

                    panjang = len(str(cell.value))

                    if panjang > max_length:

                        max_length = panjang

                except:

                    pass

            ws.column_dimensions[column_letter].width = min(max_length + 3, 50)

        # ------------------------------------------
        # Tinggi Header
        # ------------------------------------------

        ws.row_dimensions[1].height = 24

        # ------------------------------------------
        # Bold Kolom Pertama
        # ------------------------------------------

        for cell in ws["A"]:

            if cell.row > 1:

                cell.font = Font(bold=True)

        # ------------------------------------------
        # Warna Sheet
        # ------------------------------------------

        ws.sheet_view.showGridLines = True
# ======================================================
# URUTAN SHEET
# ======================================================

writer.book.move_sheet(
    writer.book["Informasi_Produk"],
    offset=-4
)

writer.book.move_sheet(
    writer.book["TopK_Perbandingan"],
    offset=-3
)

writer.book.move_sheet(
    writer.book["Produk_Sama"],
    offset=-2
)

writer.book.move_sheet(
    writer.book["Ranking_Lengkap"],
    offset=-1
)
writer.book.move_sheet(
    writer.book["Summary"],
    offset=0
)

writer.book.move_sheet(
    writer.book["Metadata"],
    offset=1
)

writer.book.move_sheet(
    writer.book["Interpretasi"],
    offset=2
)

# ======================================================
# PROPERTIES WORKBOOK
# ======================================================

writer.book.properties.creator = "Muhammad Rais"

writer.book.properties.title = "Perbandingan Top-K Recommendation"

writer.book.properties.subject = "Content-Based Recommendation"

writer.book.properties.description = (
    "Perbandingan metode Cosine Similarity, "
    "Jaccard Similarity, Euclidean Distance, "
    "dan Manhattan Distance"
)
print()
print("Output Excel :", output_excel)
# ==========================================================
# GRAFIK RUNTIME - SEMUA METODE
# ==========================================================

print()
print("=" * 70)
print("MEMBUAT GRAFIK RUNTIME")
print("=" * 70)

def simpan_gambar_runtime(path):
    plt.savefig(path, dpi=300, bbox_inches="tight")
    plt.close()
    print("Output :", path)

# 1. Grafik gabungan empat metode
plt.figure(figsize=(11, 6))
plt.plot(runtime_df["Jumlah Produk"], runtime_df["Cosine (detik)"], marker="o", linewidth=2, label="Cosine")
plt.plot(runtime_df["Jumlah Produk"], runtime_df["Jaccard (detik)"], marker="s", linewidth=2, label="Jaccard")
plt.plot(runtime_df["Jumlah Produk"], runtime_df["Euclidean (detik)"], marker="^", linewidth=2, label="Euclidean")
plt.plot(runtime_df["Jumlah Produk"], runtime_df["Manhattan (detik)"], marker="D", linewidth=2, label="Manhattan")
plt.title("Perbandingan Waktu Komputasi Setiap Metode Similarity", fontsize=14, fontweight="bold")
plt.xlabel("Jumlah Produk")
plt.ylabel("Waktu Komputasi (detik)")
plt.xticks(jumlah_uji)
plt.xlim(100, jumlah_produk)
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
simpan_gambar_runtime(os.path.join(OUTPUT_FOLDER, "08_Runtime_Gabungan.png"))

# 2-5. Grafik runtime masing-masing metode
def buat_grafik_runtime_individual(kolom, nama_metode, nama_file, marker):
    plt.figure(figsize=(10, 6))
    x = runtime_df["Jumlah Produk"]
    y = runtime_df[kolom]
    plt.plot(x, y, marker=marker, linewidth=2)
    plt.title(f"Waktu Komputasi {nama_metode}", fontsize=14, fontweight="bold")
    plt.xlabel("Jumlah Produk")
    plt.ylabel("Waktu Komputasi (detik)")
    plt.xticks(jumlah_uji)
    plt.xlim(100, jumlah_produk)
    plt.grid(True, alpha=0.3)

    for xi, yi in zip(x, y):
        plt.annotate(f"{yi:.6f}", (xi, yi), xytext=(0, 6), textcoords="offset points", ha="center", fontsize=8)

    plt.tight_layout()
    simpan_gambar_runtime(os.path.join(OUTPUT_FOLDER, nama_file))

buat_grafik_runtime_individual("Cosine (detik)", "Cosine Similarity", "09_Runtime_Cosine.png", "o")
buat_grafik_runtime_individual("Jaccard (detik)", "Jaccard Similarity", "10_Runtime_Jaccard.png", "s")
buat_grafik_runtime_individual("Euclidean (detik)", "Euclidean Similarity", "11_Runtime_Euclidean.png", "^")
buat_grafik_runtime_individual("Manhattan (detik)", "Manhattan Similarity", "12_Runtime_Manhattan.png", "D")

# 6. Grafik batang runtime pada seluruh dataset (996 produk)
runtime_akhir = runtime_df.iloc[-1]
metode_runtime = ["Cosine", "Jaccard", "Euclidean", "Manhattan"]
nilai_runtime = [
    runtime_akhir["Cosine (detik)"],
    runtime_akhir["Jaccard (detik)"],
    runtime_akhir["Euclidean (detik)"],
    runtime_akhir["Manhattan (detik)"]
]

plt.figure(figsize=(9, 6))
bars = plt.bar(metode_runtime, nilai_runtime, edgecolor="black")
plt.title(f"Perbandingan Waktu Komputasi ({jumlah_produk} Produk)", fontsize=14, fontweight="bold")
plt.xlabel("Metode Similarity")
plt.ylabel("Waktu Komputasi (detik)")
plt.grid(axis="y", alpha=0.3)

for bar, nilai in zip(bars, nilai_runtime):
    plt.annotate(f"{nilai:.6f}", (bar.get_x() + bar.get_width()/2, nilai), xytext=(0, 5), textcoords="offset points", ha="center", fontsize=9)

plt.tight_layout()
simpan_gambar_runtime(os.path.join(OUTPUT_FOLDER, "13_Runtime_Bar_996.png"))

# ==========================================================
# GRAFIK TOP-K INDIVIDUAL BERUPA DIAGRAM BATANG
# BERDASARKAN NAMA PRODUK
# ==========================================================

def buat_grafik_topk_batang(df, metode, filename):

    produk = df["Nama Produk"].astype(str).tolist()

    similarity = pd.to_numeric(
        df["Similarity"],
        errors="coerce"
    ).to_numpy()

    x = np.arange(len(produk))

    plt.figure(figsize=(16, 8))

    bars = plt.bar(
        x,
        similarity,
        edgecolor="black"
    )

    plt.title(
        f"Top-{len(df)} Recommendation - {metode}",
        fontsize=14,
        fontweight="bold"
    )

    plt.xlabel(
        "Nama Produk",
        fontsize=11
    )

    plt.ylabel(
        "Similarity",
        fontsize=11
    )

    plt.xticks(
        x,
        produk,
        rotation=45,
        ha="right"
    )

    plt.grid(
        axis="y",
        alpha=0.3
    )

    # Menampilkan nilai similarity di atas batang
    for bar, nilai in zip(bars, similarity):

        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{nilai:.4f}",
            ha="center",
            va="bottom",
            fontsize=8
        )

    plt.tight_layout()

    grafik_file = os.path.join(
        OUTPUT_FOLDER,
        filename
    )

    plt.savefig(
        grafik_file,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print("Output :", grafik_file)


print()
print("=" * 70)
print("MEMBUAT DIAGRAM BATANG TOP-K")
print("=" * 70)


# ==========================================================
# COSINE
# ==========================================================

buat_grafik_topk_batang(
    topk_cosine,
    "Cosine",
    "04_Grafik_TopK_Cosine_Batang.png"
)


# ==========================================================
# JACCARD
# ==========================================================

buat_grafik_topk_batang(
    topk_jaccard,
    "Jaccard",
    "05_Grafik_TopK_Jaccard_Batang.png"
)


# ==========================================================
# EUCLIDEAN
# ==========================================================

buat_grafik_topk_batang(
    topk_euclidean,
    "Euclidean",
    "06_Grafik_TopK_Euclidean_Batang.png"
)


# ==========================================================
# MANHATTAN
# ==========================================================

buat_grafik_topk_batang(
    topk_manhattan,
    "Manhattan",
    "07_Grafik_TopK_Manhattan_Batang.png"
)

# ==========================================================
# GRAFIK PERBANDINGAN TOP-K DALAM BENTUK DIAGRAM BATANG
# ==========================================================

print()
print("=" * 70)
print("MEMBUAT DIAGRAM BATANG PERBANDINGAN TOP-K")
print("=" * 70)

ranking = np.arange(1, top_k + 1)

lebar = 0.20

plt.figure(figsize=(14, 7))

plt.bar(
    ranking - 1.5 * lebar,
    topk_cosine["Similarity"],
    width=lebar,
    label="Cosine",
    edgecolor="black"
)

plt.bar(
    ranking - 0.5 * lebar,
    topk_jaccard["Similarity"],
    width=lebar,
    label="Jaccard",
    edgecolor="black"
)

plt.bar(
    ranking + 0.5 * lebar,
    topk_euclidean["Similarity"],
    width=lebar,
    label="Euclidean",
    edgecolor="black"
)

plt.bar(
    ranking + 1.5 * lebar,
    topk_manhattan["Similarity"],
    width=lebar,
    label="Manhattan",
    edgecolor="black"
)

plt.title(
    "Perbandingan Nilai Similarity Top-K",
    fontsize=14,
    fontweight="bold"
)

plt.xlabel(
    "Ranking",
    fontsize=11
)

plt.ylabel(
    "Similarity",
    fontsize=11
)

plt.xticks(
    ranking
)

plt.grid(
    axis="y",
    alpha=0.3
)

plt.legend()

plt.tight_layout()

grafik_file = os.path.join(
    OUTPUT_FOLDER,
    "02_Grafik_Perbandingan_TopK_Batang.png"
)

plt.savefig(
    grafik_file,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("Output :", grafik_file)

# ==========================================================
# GRAFIK KONSISTENSI METODE
# ==========================================================

print()
print("=" * 70)
print("MEMBUAT GRAFIK KONSISTENSI")
print("=" * 70)

konsistensi = [

    jumlah_4,
    jumlah_3,
    jumlah_2,
    jumlah_1

]

label = [

    "4 Metode",
    "3 Metode",
    "2 Metode",
    "1 Metode"

]

plt.figure(figsize=(8,5))

plt.bar(
    label,
    konsistensi
)

plt.title("Jumlah Produk Berdasarkan Konsistensi Rekomendasi")
plt.xlabel("Jumlah Metode")
plt.ylabel("Jumlah Produk")

for i, v in enumerate(konsistensi):

    plt.text(
        i,
        v,
        str(v),
        ha="center",
        va="bottom"
    )

grafik2 = os.path.join(
    OUTPUT_FOLDER,
    "03_Konsistensi_Rekomendasi.png"
)

plt.savefig(
    grafik2,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("Output :", grafik2)
print("=" * 70)
print("FILE YANG BERHASIL DIBUAT")
print("=" * 70)

print("01_Hasil_Perbandingan_TopK.xlsx")
print("02_Grafik_Perbandingan_TopK.png")
print("03_Konsistensi_Rekomendasi.png")
print("04_Grafik_TopK_Cosine_NamaProduk.png")
print("05_Grafik_TopK_Jaccard_NamaProduk.png")
print("06_Grafik_TopK_Euclidean_NamaProduk.png")
print("07_Grafik_TopK_Manhattan_NamaProduk.png")
print("08_Runtime_Gabungan.png")
print("09_Runtime_Cosine.png")
print("10_Runtime_Jaccard.png")
print("11_Runtime_Euclidean.png")
print("12_Runtime_Manhattan.png")
print("13_Runtime_Bar_996.png")
print("04_Kesimpulan_Otomatis.txt")
print("05_Interpretasi_Perbandingan.txt")
print("06_Laporan_Analisis_Lengkap.txt")

print()
print("=" * 70)
print("PERBANDINGAN TOP-K SELESAI")
print("=" * 70)
print("Output Folder :")
print(OUTPUT_FOLDER)

print()
print("=" * 70)
print("VALIDASI FILE RUNTIME")
print("=" * 70)

file_runtime = [
    "08_Runtime_Gabungan.png",
    "09_Runtime_Cosine.png",
    "10_Runtime_Jaccard.png",
    "11_Runtime_Euclidean.png",
    "12_Runtime_Manhattan.png",
    "13_Runtime_Bar_996.png"
]

for nama_file in file_runtime:
    path_file = os.path.join(OUTPUT_FOLDER, nama_file)
    if os.path.exists(path_file):
        print(f"✓ {nama_file}")
    else:
        print(f"✗ {nama_file} TIDAK DITEMUKAN")

assert len(runtime_df) == len(jumlah_uji)
assert runtime_df.iloc[-1]["Jumlah Produk"] == jumlah_produk


# ==========================================================
# RINGKASAN HASIL
# ==========================================================

print()
print("=" * 70)
print("RINGKASAN HASIL")
print("=" * 70)

print(f"Produk Dipilih        : {identitas.loc[produk_index,'product_name']}")
print(f"Brand                 : {identitas.loc[produk_index,'brand']}")
print(f"Flavor                : {identitas.loc[produk_index,'flavor']}")
print(f"Volume                : {identitas.loc[produk_index,'volume']}")
print(f"Harga                 : {identitas.loc[produk_index,'price']}")
print()

print(f"Jumlah Produk         : {jumlah_produk}")
print(f"Top-K                 : {top_k}")
print(f"Produk Unik           : {total_unik}")
print()

print(f"Muncul pada 4 Metode  : {jumlah_4}")
print(f"Muncul pada 3 Metode  : {jumlah_3}")
print(f"Muncul pada 2 Metode  : {jumlah_2}")
print(f"Muncul pada 1 Metode  : {jumlah_1}")
print()

print(f"Running Time          : {running_time:.4f} detik")
print("Kompleksitas          : O(n log n)")
print()
print("=" * 70)
print("VALIDASI STATISTIK")
print("=" * 70)

if len(statistik_df) == 12:
    print("✓ Statistik Valid")
else:
    print("✗ Statistik Tidak Valid")

print("Jumlah Parameter :", len(statistik_df))
print()
print("=" * 70)
print("VALIDASI RANKING METODE")
print("=" * 70)

if len(ranking_metode) == 4:

    print("✓ Ranking Metode Valid")

else:

    print("✗ Ranking Metode Tidak Valid")

print("Jumlah Metode :", len(ranking_metode))
# ==========================================================
# VALIDASI HASIL
# ==========================================================
print()
print("=" * 70)
print("VALIDASI SKOR METODE")
print("=" * 70)

if len(skor_metode) == 4:

    print("✓ Skor Metode Valid")

else:

    print("✗ Skor Metode Tidak Valid")

print("Jumlah Metode :", len(skor_metode))
print()
print("=" * 70)
print("VALIDASI HASIL")
print("=" * 70)
print()
print("=" * 70)
print("VALIDASI RANKING METODE")
print("=" * 70)

if len(ranking_metode) == 4:

    print("✓ Ranking Metode Valid")

else:

    print("✗ Ranking Metode Tidak Valid")

print("Jumlah Metode :", len(ranking_metode))

assert len(topk_cosine) == top_k
assert len(topk_jaccard) == top_k
assert len(topk_euclidean) == top_k
assert len(topk_manhattan) == top_k

print("✓ Top-K Cosine Valid")
print("✓ Top-K Jaccard Valid")
print("✓ Top-K Euclidean Valid")
print("✓ Top-K Manhattan Valid")

print()
print("Jumlah Ranking Lengkap :", len(ranking_lengkap_df))
print("Jumlah Produk          :", jumlah_produk)

if len(ranking_lengkap_df) == jumlah_produk - 1:

    print("✓ Ranking Lengkap Valid")

else:

    print("✗ Ranking Lengkap Tidak Sesuai")
print()
print("=" * 70)
print("VALIDASI LAPORAN")
print("=" * 70)

if os.path.exists(laporan_file):

    print("✓ Laporan Analisis Lengkap Berhasil Dibuat")

else:

    print("✗ Laporan Gagal Dibuat")
print()
print("=" * 70)
print("SELESAI")
print("=" * 70)

print(f"Folder Output : {OUTPUT_FOLDER}")
print()
print("File yang dihasilkan :")
print("1. 01_Hasil_Perbandingan_TopK.xlsx")
print("2. 05_Interpretasi_Perbandingan.txt")
print()
print("Program selesai dijalankan.")