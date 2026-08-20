import os
import time
import numpy as np
import pandas as pd
import psutil


# ==========================================================
# 25_Evaluation_Method.py - FINAL ALL QUERY
#
# Membaca Ground Truth dari:
#   hasil\01_Ground_Truth.xlsx
#
# Evaluasi dilakukan untuk SELURUH QUERY.
#
# Dataset:
#   996 produk
#
# Query:
#   setiap produk menjadi query
#
# Relevansi:
#   Brand + Flavor + Volume sama
#
# Produk query sendiri dikeluarkan.
#
# K:
#   1, 3, 5, 10
#
# Metrik:
#   Precision@k
#   Recall@k
#   F1-Score@k
#   MRR
#   Runtime
#   Memory
# ==========================================================


BASE_FOLDER = r"C:\skripsi rais\perhitungan similarity"

INFO_FILE = os.path.join(
    BASE_FOLDER,
    "output",
    "04_Informasi_Produk.xlsx"
)

GROUND_TRUTH_FILE = os.path.join(
    BASE_FOLDER,
    "hasil",
    "01_Ground_Truth.xlsx"
)

OUTPUT_FILE = os.path.join(
    BASE_FOLDER,
    "hasil",
    "25_Evaluation_Method.xlsx"
)

METHOD_FILES = {

    "Cosine":
        os.path.join(
            BASE_FOLDER,
            "hasil",
            "17_Cosine_Similarity.xlsx"
        ),

    "Jaccard":
        os.path.join(
            BASE_FOLDER,
            "hasil",
            "18_Jaccard_Similarity_Matrix.xlsx"
        ),

    "Euclidean":
        os.path.join(
            BASE_FOLDER,
            "hasil",
            "19_Euclidean_Similarity.xlsx"
        ),

    "Manhattan":
        os.path.join(
            BASE_FOLDER,
            "hasil",
            "20_Manhattan_Similarity.xlsx"
        )

}

K_VALUES = [1, 3, 5, 10]


# ==========================================================
# HAPUS OUTPUT LAMA
# ==========================================================

print("\n" + "=" * 80)
print("MENGHAPUS OUTPUT EVALUASI LAMA")
print("=" * 80)

if os.path.exists(OUTPUT_FILE):

    os.remove(OUTPUT_FILE)

    print(
        "✓ 25_Evaluation_Method.xlsx lama dihapus"
    )

else:

    print(
        "✓ Tidak ada output lama"
    )


# ==========================================================
# VALIDASI FILE
# ==========================================================

required = {

    "Informasi Produk":
        INFO_FILE,

    "Ground Truth":
        GROUND_TRUTH_FILE

}

required.update(
    METHOD_FILES
)

for nama, path in required.items():

    if not os.path.exists(path):

        raise FileNotFoundError(
            f"File {nama} tidak ditemukan:\n{path}"
        )


# ==========================================================
# BACA INFORMASI PRODUK
# ==========================================================

print("\n" + "=" * 80)
print("MEMBACA DATA PRODUK")
print("=" * 80)

info = pd.read_excel(
    INFO_FILE
)

n = len(info)

print(
    "Jumlah Produk :",
    n
)

if n != 996:

    print(
        f"PERINGATAN: dataset berisi {n} produk."
    )


# ==========================================================
# BACA GROUND TRUTH
# ==========================================================

print("\n" + "=" * 80)
print("MEMBACA GROUND TRUTH")
print("=" * 80)

gt = pd.read_excel(
    GROUND_TRUTH_FILE,
    sheet_name="Ground_Truth"
)

query_summary = pd.read_excel(
    GROUND_TRUTH_FILE,
    sheet_name="Ringkasan_Query"
)

print(
    "Jumlah pasangan relevan :",
    len(gt)
)

print(
    "Jumlah query :",
    len(query_summary)
)

print(
    "Kolom Ground Truth:"
)

print(
    list(gt.columns)
)


# ==========================================================
# VALIDASI GROUND TRUTH
# ==========================================================

gt_required = [

    "query_index",

    "query_id",

    "candidate_index",

    "candidate_id",

    "Skor Relevansi",

    "Relevan"

]

missing_gt = [

    c
    for c in gt_required
    if c not in gt.columns

]

if missing_gt:

    raise ValueError(
        "Kolom Ground Truth tidak lengkap:\n"
        + str(missing_gt)
    )


if len(query_summary) != n:

    raise ValueError(
        f"Jumlah query Ground Truth = "
        f"{len(query_summary)}, "
        f"sedangkan dataset = {n}.\n"
        "Ground Truth harus dibuat untuk seluruh produk."
    )


# ==========================================================
# BENTUK DICTIONARY GROUND TRUTH
# ==========================================================
#
# ground_truth[query_index]
# =
# set(candidate_index yang relevan)
#
# ==========================================================

ground_truth = {

    i: set()

    for i in range(n)

}


for _, row in gt.iterrows():

    q = int(
        row["query_index"]
    )

    c = int(
        row["candidate_index"]
    )

    if q < 0 or q >= n:

        raise ValueError(
            f"query_index tidak valid: {q}"
        )

    if c < 0 or c >= n:

        raise ValueError(
            f"candidate_index tidak valid: {c}"
        )

    if q == c:

        raise ValueError(
            "Produk query sendiri ditemukan "
            "di Ground Truth."
        )

    if int(
        row["Skor Relevansi"]
    ) == 3 and int(
        row["Relevan"]
    ) == 1:

        ground_truth[q].add(
            c
        )


jumlah_query = n

query_dengan_relevan = sum(
    1
    for x in ground_truth.values()
    if len(x) > 0
)

total_relevan = sum(
    len(x)
    for x in ground_truth.values()
)


print(
    "\nJumlah Query              :",
    jumlah_query
)

print(
    "Query dengan relevan      :",
    query_dengan_relevan
)

print(
    "Query tanpa relevan       :",
    jumlah_query - query_dengan_relevan
)

print(
    "Total pasangan relevan   :",
    total_relevan
)


# ==========================================================
# TOP-K
# ==========================================================

def top_k_indices(
    matrix,
    query_idx,
    k
):

    values = matrix[
        query_idx
    ].copy()

    # Produk query sendiri tidak boleh muncul
    values[
        query_idx
    ] = -np.inf

    ranking = np.argsort(
        values
    )[::-1]

    return ranking[:k]


# ==========================================================
# MRR
# ==========================================================

def reciprocal_rank(
    matrix,
    query_idx,
    relevant
):

    if not relevant:

        return 0.0

    values = matrix[
        query_idx
    ].copy()

    values[
        query_idx
    ] = -np.inf

    ranking = np.argsort(
        values
    )[::-1]

    for rank, idx in enumerate(
        ranking,
        start=1
    ):

        if int(idx) in relevant:

            return 1.0 / rank

    return 0.0


# ==========================================================
# EVALUASI SATU MATRIX
# ==========================================================

def evaluate_matrix(
    matrix,
    k
):

    process = psutil.Process(
        os.getpid()
    )

    start = time.perf_counter()

    precision_values = []
    recall_values = []
    f1_values = []
    mrr_values = []

    detail = []

    for q in range(n):

        relevant = ground_truth[q]

        # Query tanpa produk relevan tidak bisa
        # memberikan informasi Precision/Recall yang
        # bermakna, sehingga tidak dimasukkan ke rata-rata.
        if not relevant:

            continue

        prediction = top_k_indices(
            matrix,
            q,
            k
        )

        prediction_set = set(
            int(x)
            for x in prediction
        )

        tp = len(
            prediction_set
            &
            relevant
        )

        precision = (
            tp / k
        )

        recall = (
            tp / len(relevant)
        )

        if (
            precision
            +
            recall
            >
            0
        ):

            f1 = (
                2
                *
                precision
                *
                recall
                /
                (
                    precision
                    +
                    recall
                )
            )

        else:

            f1 = 0.0

        mrr = reciprocal_rank(
            matrix,
            q,
            relevant
        )

        precision_values.append(
            precision
        )

        recall_values.append(
            recall
        )

        f1_values.append(
            f1
        )

        mrr_values.append(
            mrr
        )

        detail.append({

            "Query Index":
                q,

            "Query ID":
                info.iloc[q]["id_produk"],

            "Query Produk":
                info.iloc[q]["product_name"],

            "Jumlah Relevan":
                len(relevant),

            "k":
                k,

            "True Positive":
                tp,

            "Precision":
                precision,

            "Recall":
                recall,

            "F1-Score":
                f1,

            "RR":
                mrr

        })


    runtime = (
        time.perf_counter()
        -
        start
    )

    memory = (
        process.memory_info().rss
        /
        (1024 ** 2)
    )

    return {

        "Precision":
            np.mean(
                precision_values
            ),

        "Recall":
            np.mean(
                recall_values
            ),

        "F1":
            np.mean(
                f1_values
            ),

        "MRR":
            np.mean(
                mrr_values
            ),

        "Runtime":
            runtime,

        "Memory":
            memory,

        "Detail":
            pd.DataFrame(
                detail
            )

    }


# ==========================================================
# EVALUASI SEMUA METODE
# ==========================================================

hasil = []

detail_all = []

query_statistics = []

for q in range(n):

    query_statistics.append({

        "Query Index":
            q,

        "Query ID":
            info.iloc[q]["id_produk"],

        "Query Produk":
            info.iloc[q]["product_name"],

        "Brand":
            info.iloc[q]["brand"],

        "Flavor":
            info.iloc[q]["flavor"],

        "Volume":
            info.iloc[q]["volume"],

        "Jumlah Produk Relevan":
            len(
                ground_truth[q]
            )

    })


for method, path in METHOD_FILES.items():

    print("\n" + "=" * 80)
    print(
        f"EVALUASI METODE : {method}"
    )
    print("=" * 80)

    print(
        "Membaca matrix..."
    )

    matrix_df = pd.read_excel(
        path,
        index_col=0
    )

    matrix = (
        matrix_df
        .astype(float)
        .to_numpy()
    )

    if matrix.shape != (
        n,
        n
    ):

        raise ValueError(
            f"Matrix {method} berukuran "
            f"{matrix.shape}, "
            f"seharusnya ({n}, {n})."
        )

    for k in K_VALUES:

        result = evaluate_matrix(
            matrix,
            k
        )

        hasil.append({

            "Metode":
                method,

            "k":
                k,

            "Jumlah Produk":
                n,

            "Jumlah Query":
                query_dengan_relevan,

            "Jumlah Query Dataset":
                n,

            "Jumlah Produk Relevan":
                total_relevan,

            "Precision@k":
                result["Precision"],

            "Recall@k":
                result["Recall"],

            "F1-Score":
                result["F1"],

            "MRR":
                result["MRR"],

            "Runtime Evaluasi (s)":
                result["Runtime"],

            "Memory (MB)":
                result["Memory"]

        })

        detail = result[
            "Detail"
        ].copy()

        detail.insert(
            0,
            "Metode",
            method
        )

        detail_all.append(
            detail
        )

        print(
            f"\nTop-{k}"
        )

        print(
            f"Precision@{k} : "
            f"{result['Precision']:.6f}"
        )

        print(
            f"Recall@{k}    : "
            f"{result['Recall']:.6f}"
        )

        print(
            f"F1@{k}        : "
            f"{result['F1']:.6f}"
        )

        print(
            f"MRR           : "
            f"{result['MRR']:.6f}"
        )

        print(
            f"Runtime       : "
            f"{result['Runtime']:.6f} s"
        )

        print(
            f"Memory        : "
            f"{result['Memory']:.3f} MB"
        )


# ==========================================================
# DATAFRAME HASIL
# ==========================================================

df = pd.DataFrame(
    hasil
)

detail_df = pd.concat(
    detail_all,
    ignore_index=True
)

query_statistics_df = pd.DataFrame(
    query_statistics
)


# ==========================================================
# VALIDASI HASIL
# ==========================================================

metode_diharapkan = {
    "Cosine",
    "Jaccard",
    "Euclidean",
    "Manhattan"
}

if set(
    df["Metode"]
) != metode_diharapkan:

    raise ValueError(
        "Empat metode similarity tidak lengkap."
    )


if set(
    df["k"]
) != set(K_VALUES):

    raise ValueError(
        "Nilai k tidak lengkap."
    )


# ==========================================================
# INFORMASI DATASET
# ==========================================================

pasangan_unik = (
    n
    *
    (n - 1)
    //
    2
)

pasangan_terarah = (
    n
    *
    (n - 1)
)

dataset_info = pd.DataFrame({

    "Parameter": [

        "Jumlah Produk",

        "Jumlah Query",

        "Kandidat per Query",

        "Total Pasangan Terarah",

        "Total Pasangan Unik",

        "Query dengan Produk Relevan",

        "Query tanpa Produk Relevan",

        "Total Pasangan Relevan",

        "Atribut Ground Truth",

        "Definisi Relevan"

    ],

    "Nilai": [

        n,

        n,

        n - 1,

        pasangan_terarah,

        pasangan_unik,

        query_dengan_relevan,

        n - query_dengan_relevan,

        total_relevan,

        "Brand + Flavor + Volume",

        "Brand, Flavor, dan Volume sama"

    ]

})


# ==========================================================
# SIMPAN OUTPUT
# ==========================================================

print("\n" + "=" * 80)
print("MENYIMPAN HASIL EVALUASI")
print("=" * 80)

os.makedirs(
    os.path.dirname(
        OUTPUT_FILE
    ),
    exist_ok=True
)

with pd.ExcelWriter(
    OUTPUT_FILE,
    engine="openpyxl"
) as writer:

    df.to_excel(
        writer,
        sheet_name="Evaluation",
        index=False
    )

    detail_df.to_excel(
        writer,
        sheet_name="Detail_Evaluation",
        index=False
    )

    query_statistics_df.to_excel(
        writer,
        sheet_name="Query_Statistics",
        index=False
    )

    dataset_info.to_excel(
        writer,
        sheet_name="Dataset_Info",
        index=False
    )


# ==========================================================
# SELESAI
# ==========================================================

print("\n" + "=" * 80)
print("EVALUASI SELESAI")
print("=" * 80)

print("\nHASIL EVALUASI:")
print(
    df.to_string(
        index=False
    )
)

print("\nVERIFIKASI:")
print(
    "✓ Ground Truth dibaca dari 01_Ground_Truth.xlsx"
)

print(
    "✓ Semua produk digunakan sebagai query"
)

print(
    "✓ Produk query sendiri dikeluarkan"
)

print(
    "✓ Relevansi = Brand + Flavor + Volume"
)

print(
    "✓ Evaluasi dilakukan untuk seluruh query"
)

print(
    "\nOUTPUT:"
)

print(
    OUTPUT_FILE
)