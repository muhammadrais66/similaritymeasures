import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import time


# ==========================================================
# 1. KONFIGURASI
# ==========================================================

INFO_FILE = r"C:\skripsi rais\perhitungan similarity\output\04_Informasi_Produk.xlsx"

COSINE_FILE = r"C:\skripsi rais\perhitungan similarity\hasil\17_Cosine_Similarity.xlsx"

JACCARD_FILE = r"C:\skripsi rais\perhitungan similarity\hasil\18_Jaccard_Similarity_Matrix.xlsx"

EUCLIDEAN_FILE = r"C:\skripsi rais\perhitungan similarity\hasil\19_Euclidean_Similarity.xlsx"

MANHATTAN_FILE = r"C:\skripsi rais\perhitungan similarity\hasil\20_Manhattan_Similarity.xlsx"


OUTPUT_FOLDER = r"C:\skripsi rais\perhitungan similarity\hasil\27_Perbandingan_Nilai_Similarity"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)


# ==========================================================
# 2. HAPUS FILE HASIL LAMA
# ==========================================================

print()
print("=" * 80)
print("MENGHAPUS FILE HASIL LAMA")
print("=" * 80)

for nama_file in os.listdir(OUTPUT_FOLDER):

    path_file = os.path.join(
        OUTPUT_FOLDER,
        nama_file
    )

    if os.path.isfile(path_file):

        try:
            os.remove(path_file)
            print("✓ Dihapus :", nama_file)

        except PermissionError:
            print("✗ Tidak dapat menghapus :", nama_file)


print("✓ Folder output siap digunakan.")


# ==========================================================
# 3. MEMBACA DATA
# ==========================================================

print()
print("=" * 80)
print("MEMBACA DATA")
print("=" * 80)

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


print("✓ File informasi produk berhasil dibaca.")
print("✓ Cosine berhasil dibaca.")
print("✓ Jaccard berhasil dibaca.")
print("✓ Euclidean berhasil dibaca.")
print("✓ Manhattan berhasil dibaca.")


# ==========================================================
# 4. VALIDASI DATA
# ==========================================================

print()
print("=" * 80)
print("VALIDASI DATA")
print("=" * 80)

jumlah_produk = len(identitas)

matrix_dict = {

    "Cosine": cosine_matrix,

    "Jaccard": jaccard_matrix,

    "Euclidean": euclidean_matrix,

    "Manhattan": manhattan_matrix

}


for nama, matrix in matrix_dict.items():

    print()
    print(nama)

    if matrix.shape[0] != jumlah_produk:

        raise ValueError(
            f"Jumlah baris matrix {nama} tidak sama dengan jumlah produk."
        )

    if matrix.shape[1] != jumlah_produk:

        raise ValueError(
            f"Jumlah kolom matrix {nama} tidak sama dengan jumlah produk."
        )

    if np.isnan(matrix).any():

        raise ValueError(
            f"Matrix {nama} mengandung NaN."
        )

    print("✓ Ukuran :", matrix.shape)
    print("✓ Tidak terdapat NaN.")


print()
print("Jumlah Produk :", jumlah_produk)


# ==========================================================
# 5. MENGAMBIL NILAI PAIRWISE
#    DIAGONAL TIDAK DIHITUNG
# ==========================================================

print()
print("=" * 80)
print("MENGAMBIL NILAI SIMILARITY PAIRWISE")
print("=" * 80)


def ambil_pairwise(matrix):

    """

    Mengambil nilai similarity antarproduk.

    Diagonal dikeluarkan karena diagonal merupakan
    similarity produk dengan dirinya sendiri.

    Hanya segitiga atas matrix yang digunakan agar
    pasangan produk tidak dihitung dua kali.

    """

    indeks = np.triu_indices_from(
        matrix,
        k=1
    )

    nilai = matrix[indeks]

    return nilai


nilai_cosine = ambil_pairwise(cosine_matrix)

nilai_jaccard = ambil_pairwise(jaccard_matrix)

nilai_euclidean = ambil_pairwise(euclidean_matrix)

nilai_manhattan = ambil_pairwise(manhattan_matrix)


print("Jumlah pasangan produk :", len(nilai_cosine))

print("Cosine    :", len(nilai_cosine))

print("Jaccard   :", len(nilai_jaccard))

print("Euclidean :", len(nilai_euclidean))

print("Manhattan :", len(nilai_manhattan))


# ==========================================================
# 6. 3.7.1 PERBANDINGAN STATISTIK NILAI SIMILARITY
# ==========================================================

print()
print("=" * 80)
print("3.7.1 PERBANDINGAN STATISTIK NILAI SIMILARITY")
print("=" * 80)


def statistik_similarity(nilai):

    return {

        "Minimum":
            np.min(nilai),

        "Maksimum":
            np.max(nilai),

        "Mean":
            np.mean(nilai),

        "Median":
            np.median(nilai),

        "Std Dev":
            np.std(nilai),

        "Variance":
            np.var(nilai),

        "Q1":
            np.percentile(nilai, 25),

        "Q3":
            np.percentile(nilai, 75),

        "IQR":
            np.percentile(nilai, 75)
            - np.percentile(nilai, 25),

        "Jumlah >= 0.75":
            np.sum(nilai >= 0.75),

        "Jumlah 0.50 - <0.75":
            np.sum(
                (nilai >= 0.50) &
                (nilai < 0.75)
            ),

        "Jumlah 0.25 - <0.50":
            np.sum(
                (nilai >= 0.25) &
                (nilai < 0.50)
            ),

        "Jumlah < 0.25":
            np.sum(nilai < 0.25)

    }


stat_cosine = statistik_similarity(
    nilai_cosine
)

stat_jaccard = statistik_similarity(
    nilai_jaccard
)

stat_euclidean = statistik_similarity(
    nilai_euclidean
)

stat_manhattan = statistik_similarity(
    nilai_manhattan
)


statistik_df = pd.DataFrame({

    "Parameter":
        list(stat_cosine.keys()),

    "Cosine":
        list(stat_cosine.values()),

    "Jaccard":
        list(stat_jaccard.values()),

    "Euclidean":
        list(stat_euclidean.values()),

    "Manhattan":
        list(stat_manhattan.values())

})


print()
print(statistik_df.to_string(index=False))


# ==========================================================
# 7. PERBANDINGAN MEAN SIMILARITY
# ==========================================================

mean_comparison = pd.DataFrame({

    "Metode": [

        "Cosine",

        "Jaccard",

        "Euclidean",

        "Manhattan"

    ],

    "Mean Similarity": [

        np.mean(nilai_cosine),

        np.mean(nilai_jaccard),

        np.mean(nilai_euclidean),

        np.mean(nilai_manhattan)

    ]

})


mean_comparison["Ranking"] = (

    mean_comparison[
        "Mean Similarity"
    ]

    .rank(
        ascending=False,
        method="min"
    )

    .astype(int)

)


mean_comparison = mean_comparison.sort_values(
    "Ranking"
).reset_index(drop=True)


print()
print("=" * 80)
print("PERBANDINGAN RATA-RATA SIMILARITY")
print("=" * 80)

print(
    mean_comparison.to_string(
        index=False
    )
)


# ==========================================================
# 8. GRAFIK 3.7.1
#    RATA-RATA SIMILARITY
# ==========================================================

plt.figure(
    figsize=(10, 6)
)

bars = plt.bar(

    mean_comparison["Metode"],

    mean_comparison["Mean Similarity"]

)

plt.title(
    "Perbandingan Rata-rata Nilai Similarity",
    fontsize=14,
    fontweight="bold"
)

plt.xlabel(
    "Metode Similarity"
)

plt.ylabel(
    "Rata-rata Similarity"
)

plt.ylim(
    0,
    max(
        mean_comparison["Mean Similarity"]
    ) * 1.20
)

plt.grid(
    axis="y",
    alpha=0.3
)


for bar, nilai in zip(
    bars,
    mean_comparison["Mean Similarity"]
):

    plt.text(

        bar.get_x()
        + bar.get_width() / 2,

        nilai,

        f"{nilai:.6f}",

        ha="center",

        va="bottom",

        fontsize=10

    )


plt.tight_layout()


grafik_mean = os.path.join(

    OUTPUT_FOLDER,

    "01_3.7.1_Rata_Rata_Similarity.png"

)


plt.savefig(
    grafik_mean,
    dpi=300,
    bbox_inches="tight"
)

plt.close()


print(
    "Output :",
    grafik_mean
)


# ==========================================================
# 9. 3.7.2 PERBANDINGAN DISTRIBUSI SIMILARITY
# ==========================================================

print()
print("=" * 80)
print("3.7.2 PERBANDINGAN DISTRIBUSI SIMILARITY")
print("=" * 80)


distribusi_df = pd.DataFrame({

    "Interval": [

        "0.00 - <0.25",

        "0.25 - <0.50",

        "0.50 - <0.75",

        "0.75 - 1.00"

    ],

    "Cosine": [

        np.sum(nilai_cosine < 0.25),

        np.sum(
            (nilai_cosine >= 0.25) &
            (nilai_cosine < 0.50)
        ),

        np.sum(
            (nilai_cosine >= 0.50) &
            (nilai_cosine < 0.75)
        ),

        np.sum(nilai_cosine >= 0.75)

    ],

    "Jaccard": [

        np.sum(nilai_jaccard < 0.25),

        np.sum(
            (nilai_jaccard >= 0.25) &
            (nilai_jaccard < 0.50)
        ),

        np.sum(
            (nilai_jaccard >= 0.50) &
            (nilai_jaccard < 0.75)
        ),

        np.sum(nilai_jaccard >= 0.75)

    ],

    "Euclidean": [

        np.sum(nilai_euclidean < 0.25),

        np.sum(
            (nilai_euclidean >= 0.25) &
            (nilai_euclidean < 0.50)
        ),

        np.sum(
            (nilai_euclidean >= 0.50) &
            (nilai_euclidean < 0.75)
        ),

        np.sum(nilai_euclidean >= 0.75)

    ],

    "Manhattan": [

        np.sum(nilai_manhattan < 0.25),

        np.sum(
            (nilai_manhattan >= 0.25) &
            (nilai_manhattan < 0.50)
        ),

        np.sum(
            (nilai_manhattan >= 0.50) &
            (nilai_manhattan < 0.75)
        ),

        np.sum(nilai_manhattan >= 0.75)

    ]

})


print()
print(
    distribusi_df.to_string(
        index=False
    )
)


# ==========================================================
# 10. GRAFIK DISTRIBUSI
# ==========================================================

x = np.arange(
    len(distribusi_df["Interval"])
)

width = 0.20


plt.figure(
    figsize=(12, 6)
)


plt.bar(

    x - 1.5 * width,

    distribusi_df["Cosine"],

    width,

    label="Cosine"

)


plt.bar(

    x - 0.5 * width,

    distribusi_df["Jaccard"],

    width,

    label="Jaccard"

)


plt.bar(

    x + 0.5 * width,

    distribusi_df["Euclidean"],

    width,

    label="Euclidean"

)


plt.bar(

    x + 1.5 * width,

    distribusi_df["Manhattan"],

    width,

    label="Manhattan"

)


plt.title(
    "Perbandingan Distribusi Nilai Similarity",
    fontsize=14,
    fontweight="bold"
)

plt.xlabel(
    "Interval Nilai Similarity"
)

plt.ylabel(
    "Jumlah Pasangan Produk"
)

plt.xticks(
    x,
    distribusi_df["Interval"]
)

plt.grid(
    axis="y",
    alpha=0.3
)

plt.legend()


plt.tight_layout()


grafik_distribusi = os.path.join(

    OUTPUT_FOLDER,

    "02_3.7.2_Distribusi_Similarity.png"

)


plt.savefig(

    grafik_distribusi,

    dpi=300,

    bbox_inches="tight"

)

plt.close()


print(
    "Output :",
    grafik_distribusi
)


# ==========================================================
# 11. PILIH PRODUK UNTUK TOP-K
# ==========================================================

print()
print("=" * 80)
print("3.7.3 PERBANDINGAN TOP-K RECOMMENDATION")
print("=" * 80)


print()
print("1. Cari Nama Produk")
print("2. Cari Brand")
print("3. Cari Flavor")
print("4. Tampilkan Semua Produk")


while True:

    pilihan = input(
        "\nPilih Menu (1-4): "
    ).strip()


    if pilihan == "1":

        keyword = input(
            "\nMasukkan Nama Produk : "
        ).strip().upper()


        hasil = identitas[

            identitas[
                "product_name"
            ]

            .astype(str)

            .str.upper()

            .str.contains(
                keyword,
                na=False
            )

        ].copy()

        break


    elif pilihan == "2":

        keyword = input(
            "\nMasukkan Brand : "
        ).strip().upper()


        hasil = identitas[

            identitas[
                "brand"
            ]

            .astype(str)

            .str.upper()

            .str.contains(
                keyword,
                na=False
            )

        ].copy()

        break


    elif pilihan == "3":

        keyword = input(
            "\nMasukkan Flavor : "
        ).strip().upper()


        hasil = identitas[

            identitas[
                "flavor"
            ]

            .astype(str)

            .str.upper()

            .str.contains(
                keyword,
                na=False
            )

        ].copy()

        break


    elif pilihan == "4":

        hasil = identitas.copy()

        break


    else:

        print(
            "Menu tidak tersedia."
        )


if hasil.empty:

    raise ValueError(
        "Produk tidak ditemukan."
    )


hasil = hasil.reset_index()


print()
print("=" * 80)
print("HASIL PENCARIAN")
print("=" * 80)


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

            input(
                f"\nPilih Produk (1-{len(hasil)}) : "
            )

        ) - 1


        if 0 <= pilih < len(hasil):

            break


        print(
            "Pilihan tidak valid."
        )


    except ValueError:

        print(
            "Input harus berupa angka."
        )


produk_index = hasil.loc[
    pilih,
    "index"
]


print()
print("=" * 80)
print("PRODUK TERPILIH")
print("=" * 80)

print(
    "Nama   :",
    identitas.loc[
        produk_index,
        "product_name"
    ]
)

print(
    "Brand  :",
    identitas.loc[
        produk_index,
        "brand"
    ]
)

print(
    "Flavor :",
    identitas.loc[
        produk_index,
        "flavor"
    ]
)

print(
    "Volume :",
    identitas.loc[
        produk_index,
        "volume"
    ]
)


top_k = int(
    input(
        "\nMasukkan jumlah Top-K : "
    )
)


if top_k < 1:

    raise ValueError(
        "Top-K minimal 1."
    )


if top_k >= jumlah_produk:

    raise ValueError(
        "Top-K harus lebih kecil dari jumlah produk."
    )


# ==========================================================
# 12. FUNGSI TOP-K
# ==========================================================

def ambil_topk(
    matrix,
    produk_index,
    top_k
):

    similarity = matrix[
        produk_index
    ].copy()


    # Hilangkan produk itu sendiri

    similarity[
        produk_index
    ] = -np.inf


    ranking = np.argsort(
        similarity
    )[::-1]


    ranking_top = ranking[
        :top_k
    ]


    hasil_topk = pd.DataFrame({

        "Ranking":
            range(
                1,
                top_k + 1
            ),

        "Nama Produk":
            identitas.loc[
                ranking_top,
                "product_name"
            ].values,

        "Brand":
            identitas.loc[
                ranking_top,
                "brand"
            ].values,

        "Flavor":
            identitas.loc[
                ranking_top,
                "flavor"
            ].values,

        "Volume":
            identitas.loc[
                ranking_top,
                "volume"
            ].values,

        "Similarity":
            similarity[
                ranking_top
            ]

    })


    hasil_topk["Similarity (%)"] = (

        hasil_topk[
            "Similarity"
        ] * 100

    ).round(2)


    return hasil_topk


topk_cosine = ambil_topk(
    cosine_matrix,
    produk_index,
    top_k
)


topk_jaccard = ambil_topk(
    jaccard_matrix,
    produk_index,
    top_k
)


topk_euclidean = ambil_topk(
    euclidean_matrix,
    produk_index,
    top_k
)


topk_manhattan = ambil_topk(
    manhattan_matrix,
    produk_index,
    top_k
)


print()
print("TOP-K COSINE")
print(
    topk_cosine.to_string(
        index=False
    )
)


print()
print("TOP-K JACCARD")
print(
    topk_jaccard.to_string(
        index=False
    )
)


print()
print("TOP-K EUCLIDEAN")
print(
    topk_euclidean.to_string(
        index=False
    )
)


print()
print("TOP-K MANHATTAN")
print(
    topk_manhattan.to_string(
        index=False
    )
)


# ==========================================================
# 13. TABEL PERBANDINGAN TOP-K
# ==========================================================

topk_comparison_df = pd.DataFrame({

    "Ranking":
        range(
            1,
            top_k + 1
        ),

    "Cosine":
        topk_cosine[
            "Similarity"
        ].values,

    "Jaccard":
        topk_jaccard[
            "Similarity"
        ].values,

    "Euclidean":
        topk_euclidean[
            "Similarity"
        ].values,

    "Manhattan":
        topk_manhattan[
            "Similarity"
        ].values

})


print()
print("=" * 80)
print("PERBANDINGAN NILAI SIMILARITY TOP-K")
print("=" * 80)

print(
    topk_comparison_df.to_string(
        index=False
    )
)


# ==========================================================
# 14. GRAFIK BATANG TOP-K
# ==========================================================

x = np.arange(
    top_k
)

width = 0.20


plt.figure(
    figsize=(14, 7)
)


plt.bar(

    x - 1.5 * width,

    topk_comparison_df["Cosine"],

    width,

    label="Cosine"

)


plt.bar(

    x - 0.5 * width,

    topk_comparison_df["Jaccard"],

    width,

    label="Jaccard"

)


plt.bar(

    x + 0.5 * width,

    topk_comparison_df["Euclidean"],

    width,

    label="Euclidean"

)


plt.bar(

    x + 1.5 * width,

    topk_comparison_df["Manhattan"],

    width,

    label="Manhattan"

)


plt.title(
    f"Perbandingan Nilai Similarity Top-{top_k}",
    fontsize=14,
    fontweight="bold"
)

plt.xlabel(
    "Ranking"
)

plt.ylabel(
    "Similarity"
)

plt.xticks(
    x,
    range(
        1,
        top_k + 1
    )
)

plt.grid(
    axis="y",
    alpha=0.3
)

plt.legend()


plt.tight_layout()


grafik_topk = os.path.join(

    OUTPUT_FOLDER,

    "03_3.7.3_Perbandingan_TopK_Batang.png"

)


plt.savefig(

    grafik_topk,

    dpi=300,

    bbox_inches="tight"

)

plt.close()


print(
    "Output :",
    grafik_topk
)


# ==========================================================
# 15. GRAFIK TOP-K MASING-MASING METODE
# ==========================================================

def grafik_topk_individual(
    df,
    metode,
    filename
):

    plt.figure(
        figsize=(12, 7)
    )


    bars = plt.bar(

        df["Ranking"].astype(str),

        df["Similarity"]

    )


    plt.title(

        f"Top-{len(df)} Recommendation - {metode}",

        fontsize=14,

        fontweight="bold"

    )


    plt.xlabel(
        "Ranking"
    )

    plt.ylabel(
        "Similarity"
    )


    plt.grid(
        axis="y",
        alpha=0.3
    )


    for bar, nilai in zip(

        bars,

        df["Similarity"]

    ):

        plt.text(

            bar.get_x()
            + bar.get_width() / 2,

            nilai,

            f"{nilai:.4f}",

            ha="center",

            va="bottom",

            fontsize=8

        )


    plt.tight_layout()


    path = os.path.join(

        OUTPUT_FOLDER,

        filename

    )


    plt.savefig(

        path,

        dpi=300,

        bbox_inches="tight"

    )

    plt.close()


    print(
        "Output :",
        path
    )


grafik_topk_individual(

    topk_cosine,

    "Cosine",

    "04_3.7.3_TopK_Cosine_Batang.png"

)


grafik_topk_individual(

    topk_jaccard,

    "Jaccard",

    "05_3.7.3_TopK_Jaccard_Batang.png"

)


grafik_topk_individual(

    topk_euclidean,

    "Euclidean",

    "06_3.7.3_TopK_Euclidean_Batang.png"

)


grafik_topk_individual(

    topk_manhattan,

    "Manhattan",

    "07_3.7.3_TopK_Manhattan_Batang.png"

)


# ==========================================================
# 16. 3.7.4 KORELASI RANKING
# ==========================================================

print()
print("=" * 80)
print("3.7.4 ANALISIS KORELASI RANKING")
print("=" * 80)


# Ambil nilai similarity setiap produk
# lalu ubah menjadi ranking.

cosine_series = pd.Series(
    cosine_matrix[produk_index]
)

jaccard_series = pd.Series(
    jaccard_matrix[produk_index]
)

euclidean_series = pd.Series(
    euclidean_matrix[produk_index]
)

manhattan_series = pd.Series(
    manhattan_matrix[produk_index]
)


# Produk yang dipilih tidak digunakan.

cosine_series.iloc[
    produk_index
] = np.nan

jaccard_series.iloc[
    produk_index
] = np.nan

euclidean_series.iloc[
    produk_index
] = np.nan

manhattan_series.iloc[
    produk_index
] = np.nan


ranking_df = pd.DataFrame({

    "Cosine":
        cosine_series,

    "Jaccard":
        jaccard_series,

    "Euclidean":
        euclidean_series,

    "Manhattan":
        manhattan_series

})


ranking_matrix = ranking_df.rank(
    ascending=False,
    method="average"
)


korelasi_ranking_df = ranking_matrix.corr(
    method="spearman"
)


print()
print(
    korelasi_ranking_df
)


# ==========================================================
# 17. GRAFIK KORELASI RANKING
# ==========================================================

plt.figure(
    figsize=(8, 6)
)


plt.imshow(
    korelasi_ranking_df,
    vmin=-1,
    vmax=1
)


plt.colorbar(
    label="Spearman Correlation"
)


plt.xticks(
    range(4),
    korelasi_ranking_df.columns
)

plt.yticks(
    range(4),
    korelasi_ranking_df.index
)


for i in range(4):

    for j in range(4):

        plt.text(

            j,
            i,

            f"{korelasi_ranking_df.iloc[i,j]:.4f}",

            ha="center",

            va="center"

        )


plt.title(
    "Korelasi Ranking Antar Metode",
    fontsize=14,
    fontweight="bold"
)

plt.tight_layout()


grafik_korelasi = os.path.join(

    OUTPUT_FOLDER,

    "08_3.7.4_Korelasi_Ranking.png"

)


plt.savefig(

    grafik_korelasi,

    dpi=300,

    bbox_inches="tight"

)

plt.close()


print(
    "Output :",
    grafik_korelasi
)


# ==========================================================
# 18. 3.7.5 KARAKTERISTIK METODE
# ==========================================================

print()
print("=" * 80)
print("3.7.5 ANALISIS PERBANDINGAN KARAKTERISTIK METODE")
print("=" * 80)


karakteristik_df = pd.DataFrame({

    "Karakteristik": [

        "Minimum Similarity",

        "Maksimum Similarity",

        "Mean Similarity",

        "Median Similarity",

        "Std Dev",

        "Q1",

        "Q3",

        "IQR",

        "Jumlah Similarity >= 0.75",

        "Jumlah Similarity 0.50 - <0.75",

        "Jumlah Similarity 0.25 - <0.50",

        "Jumlah Similarity <0.25"

    ],

    "Cosine": [

        stat_cosine["Minimum"],

        stat_cosine["Maksimum"],

        stat_cosine["Mean"],

        stat_cosine["Median"],

        stat_cosine["Std Dev"],

        stat_cosine["Q1"],

        stat_cosine["Q3"],

        stat_cosine["IQR"],

        stat_cosine["Jumlah >= 0.75"],

        stat_cosine["Jumlah 0.50 - <0.75"],

        stat_cosine["Jumlah 0.25 - <0.50"],

        stat_cosine["Jumlah < 0.25"]

    ],

    "Jaccard": [

        stat_jaccard["Minimum"],

        stat_jaccard["Maksimum"],

        stat_jaccard["Mean"],

        stat_jaccard["Median"],

        stat_jaccard["Std Dev"],

        stat_jaccard["Q1"],

        stat_jaccard["Q3"],

        stat_jaccard["IQR"],

        stat_jaccard["Jumlah >= 0.75"],

        stat_jaccard["Jumlah 0.50 - <0.75"],

        stat_jaccard["Jumlah 0.25 - <0.50"],

        stat_jaccard["Jumlah < 0.25"]

    ],

    "Euclidean": [

        stat_euclidean["Minimum"],

        stat_euclidean["Maksimum"],

        stat_euclidean["Mean"],

        stat_euclidean["Median"],

        stat_euclidean["Std Dev"],

        stat_euclidean["Q1"],

        stat_euclidean["Q3"],

        stat_euclidean["IQR"],

        stat_euclidean["Jumlah >= 0.75"],

        stat_euclidean["Jumlah 0.50 - <0.75"],

        stat_euclidean["Jumlah 0.25 - <0.50"],

        stat_euclidean["Jumlah < 0.25"]

    ],

    "Manhattan": [

        stat_manhattan["Minimum"],

        stat_manhattan["Maksimum"],

        stat_manhattan["Mean"],

        stat_manhattan["Median"],

        stat_manhattan["Std Dev"],

        stat_manhattan["Q1"],

        stat_manhattan["Q3"],

        stat_manhattan["IQR"],

        stat_manhattan["Jumlah >= 0.75"],

        stat_manhattan["Jumlah 0.50 - <0.75"],

        stat_manhattan["Jumlah 0.25 - <0.50"],

        stat_manhattan["Jumlah < 0.25"]

    ]

})


print()
print(
    karakteristik_df.to_string(
        index=False
    )
)


# ==========================================================
# 19. ANALISIS OTOMATIS KARAKTERISTIK
# ==========================================================

metode_mean_tertinggi = mean_comparison.iloc[0]

metode_mean_terendah = mean_comparison.iloc[-1]


analisis_karakteristik = []


analisis_karakteristik.append(
    "ANALISIS PERBANDINGAN KARAKTERISTIK METODE"
)

analisis_karakteristik.append(
    "=" * 80
)

analisis_karakteristik.append("")


analisis_karakteristik.append(

    f"Metode dengan rata-rata similarity tertinggi "
    f"adalah {metode_mean_tertinggi['Metode']} "
    f"dengan nilai "
    f"{metode_mean_tertinggi['Mean Similarity']:.6f}."

)


analisis_karakteristik.append(

    f"Metode dengan rata-rata similarity terendah "
    f"adalah {metode_mean_terendah['Metode']} "
    f"dengan nilai "
    f"{metode_mean_terendah['Mean Similarity']:.6f}."

)


analisis_karakteristik.append("")


# Standar deviasi tertinggi

std_values = {

    "Cosine":
        stat_cosine["Std Dev"],

    "Jaccard":
        stat_jaccard["Std Dev"],

    "Euclidean":
        stat_euclidean["Std Dev"],

    "Manhattan":
        stat_manhattan["Std Dev"]

}


metode_std_tertinggi = max(
    std_values,
    key=std_values.get
)


metode_std_terendah = min(
    std_values,
    key=std_values.get
)


analisis_karakteristik.append(

    f"Variasi nilai similarity terbesar "
    f"ditunjukkan oleh metode {metode_std_tertinggi} "
    f"dengan standar deviasi "
    f"{std_values[metode_std_tertinggi]:.6f}."

)


analisis_karakteristik.append(

    f"Variasi nilai similarity terkecil "
    f"ditunjukkan oleh metode {metode_std_terendah} "
    f"dengan standar deviasi "
    f"{std_values[metode_std_terendah]:.6f}."

)


analisis_karakteristik.append("")


analisis_karakteristik.append(

    "Perbandingan karakteristik dilakukan berdasarkan "
    "rentang nilai, rata-rata, median, penyebaran, "
    "dan distribusi nilai similarity."

)


analisis_karakteristik.append(

    "Nilai similarity yang lebih tinggi menunjukkan "
    "tingkat kemiripan yang lebih besar menurut "
    "metode yang digunakan."

)


analisis_karakteristik.append(

    "Perbedaan skala distribusi similarity antar metode "
    "perlu diperhatikan ketika membandingkan nilai "
    "similarity secara langsung."

)


# ==========================================================
# 20. SIMPAN ANALISIS KARAKTERISTIK
# ==========================================================

karakteristik_txt = os.path.join(

    OUTPUT_FOLDER,

    "09_3.7.5_Analisis_Karakteristik.txt"

)


with open(

    karakteristik_txt,

    "w",

    encoding="utf-8"

) as f:

    f.write(

        "\n".join(
            analisis_karakteristik
        )

    )


print(
    "Output :",
    karakteristik_txt
)


# ==========================================================
# 21. RINGKASAN PERBANDINGAN 3.7
# ==========================================================

ringkasan_df = pd.DataFrame({

    "Komponen": [

        "3.7.1 Statistik Nilai Similarity",

        "3.7.2 Distribusi Similarity",

        "3.7.3 Top-K Recommendation",

        "3.7.4 Korelasi Ranking",

        "3.7.5 Karakteristik Metode"

    ],

    "Hasil": [

        "Statistik deskriptif setiap metode",

        "Distribusi similarity berdasarkan interval",

        f"Perbandingan Top-{top_k}",

        "Korelasi Spearman ranking",

        "Perbandingan rentang dan penyebaran"

    ]

})


# ==========================================================
# 22. SIMPAN SEMUA HASIL KE EXCEL
# ==========================================================

print()
print("=" * 80)
print("MENYIMPAN HASIL KE EXCEL")
print("=" * 80)


output_excel = os.path.join(

    OUTPUT_FOLDER,

    "00_Hasil_Perbandingan_Nilai_Similarity.xlsx"

)


with pd.ExcelWriter(

    output_excel,

    engine="openpyxl"

) as writer:


    # 3.7.1

    statistik_df.to_excel(

        writer,

        sheet_name="3.7.1_Statistik",

        index=False

    )


    mean_comparison.to_excel(

        writer,

        sheet_name="Mean_Similarity",

        index=False

    )


    # 3.7.2

    distribusi_df.to_excel(

        writer,

        sheet_name="3.7.2_Distribusi",

        index=False

    )


    # 3.7.3

    topk_cosine.to_excel(

        writer,

        sheet_name="TopK_Cosine",

        index=False

    )


    topk_jaccard.to_excel(

        writer,

        sheet_name="TopK_Jaccard",

        index=False

    )


    topk_euclidean.to_excel(

        writer,

        sheet_name="TopK_Euclidean",

        index=False

    )


    topk_manhattan.to_excel(

        writer,

        sheet_name="TopK_Manhattan",

        index=False

    )


    topk_comparison_df.to_excel(

        writer,

        sheet_name="3.7.3_TopK_Perbandingan",

        index=False

    )


    # 3.7.4

    korelasi_ranking_df.to_excel(

        writer,

        sheet_name="3.7.4_Korelasi",

        index=True

    )


    # 3.7.5

    karakteristik_df.to_excel(

        writer,

        sheet_name="3.7.5_Karakteristik",

        index=False

    )


    ringkasan_df.to_excel(

        writer,

        sheet_name="Ringkasan_3.7",

        index=False

    )


# ==========================================================
# 23. FORMAT EXCEL
# ==========================================================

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

    color="FFFFFF"

)


center = Alignment(

    horizontal="center",

    vertical="center"

)


left = Alignment(

    horizontal="left",

    vertical="center"

)


thin = Side(
    style="thin"
)


border = Border(

    left=thin,

    right=thin,

    top=thin,

    bottom=thin

)


from openpyxl import load_workbook


wb = load_workbook(
    output_excel
)


for ws in wb.worksheets:


    ws.freeze_panes = "A2"


    ws.auto_filter.ref = ws.dimensions


    for cell in ws[1]:

        cell.fill = header_fill

        cell.font = header_font

        cell.alignment = center

        cell.border = border


    for row in ws.iter_rows(
        min_row=2
    ):

        for cell in row:

            cell.border = border


            if isinstance(
                cell.value,
                str
            ):

                cell.alignment = left

            else:

                cell.alignment = center


            if isinstance(
                cell.value,
                float
            ):

                cell.number_format = "0.000000"


    for column in ws.columns:

        max_length = 0

        column_letter = get_column_letter(
            column[0].column
        )


        for cell in column:

            try:

                panjang = len(
                    str(cell.value)
                )

                max_length = max(
                    max_length,
                    panjang
                )

            except:

                pass


        ws.column_dimensions[
            column_letter
        ].width = min(
            max_length + 3,
            50
        )


    ws.row_dimensions[
        1
    ].height = 24


    ws.sheet_view.showGridLines = True


wb.save(
    output_excel
)


print(
    "Output Excel :",
    output_excel
)


# ==========================================================
# 24. KESIMPULAN OTOMATIS
# ==========================================================

print()
print("=" * 80)
print("KESIMPULAN PERBANDINGAN NILAI SIMILARITY")
print("=" * 80)


kesimpulan = []


kesimpulan.append(

    f"Analisis dilakukan terhadap {jumlah_produk} produk "
    f"dengan empat metode similarity, yaitu Cosine, "
    f"Jaccard, Euclidean, dan Manhattan."

)


kesimpulan.append(

    f"Rata-rata similarity tertinggi diperoleh oleh "
    f"metode {metode_mean_tertinggi['Metode']} "
    f"dengan nilai "
    f"{metode_mean_tertinggi['Mean Similarity']:.6f}."

)


kesimpulan.append(

    f"Rata-rata similarity terendah diperoleh oleh "
    f"metode {metode_mean_terendah['Metode']} "
    f"dengan nilai "
    f"{metode_mean_terendah['Mean Similarity']:.6f}."

)


kesimpulan.append(

    f"Analisis Top-{top_k} dilakukan berdasarkan produk "
    f"{identitas.loc[produk_index, 'product_name']}."

)


kesimpulan.append(

    "Korelasi Spearman digunakan untuk mengetahui "
    "tingkat kesamaan urutan ranking yang dihasilkan "
    "oleh masing-masing metode."

)


kesimpulan.append(

    "Perbandingan karakteristik dilakukan menggunakan "
    "minimum, maksimum, mean, median, standar deviasi, "
    "kuartil, IQR, dan distribusi nilai similarity."

)


kesimpulan.append(

    "Hasil analisis ini digunakan sebagai dasar "
    "pembahasan perbandingan metode similarity pada Bab IV."

)


kesimpulan_file = os.path.join(

    OUTPUT_FOLDER,

    "10_Kesimpulan_Perbandingan_Nilai_Similarity.txt"

)


with open(

    kesimpulan_file,

    "w",

    encoding="utf-8"

) as f:

    for kalimat in kesimpulan:

        f.write(
            "- " + kalimat + "\n"
        )


for kalimat in kesimpulan:

    print(
        "-",
        kalimat
    )


# ==========================================================
# 25. SELESAI
# ==========================================================

print()
print("=" * 80)
print("PERBANDINGAN NILAI SIMILARITY SELESAI")
print("=" * 80)

print()
print("Folder Output :")
print(
    OUTPUT_FOLDER
)

print()
print("FILE HASIL:")

print(
    "00_Hasil_Perbandingan_Nilai_Similarity.xlsx"
)

print(
    "01_3.7.1_Rata_Rata_Similarity.png"
)

print(
    "02_3.7.2_Distribusi_Similarity.png"
)

print(
    "03_3.7.3_Perbandingan_TopK_Batang.png"
)

print(
    "04_3.7.3_TopK_Cosine_Batang.png"
)

print(
    "05_3.7.3_TopK_Jaccard_Batang.png"
)

print(
    "06_3.7.3_TopK_Euclidean_Batang.png"
)

print(
    "07_3.7.3_TopK_Manhattan_Batang.png"
)

print(
    "08_3.7.4_Korelasi_Ranking.png"
)

print(
    "09_3.7.5_Analisis_Karakteristik.txt"
)

print(
    "10_Kesimpulan_Perbandingan_Nilai_Similarity.txt"
)

print()
print("=" * 80)
print("PROGRAM SELESAI")
print("=" * 80)