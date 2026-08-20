import os
import numpy as np
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment


# ==========================================================
# 26_Comparison_Method.py - FINAL
# ==========================================================
#
# Membandingkan 4 metode similarity:
#   1. Cosine
#   2. Jaccard
#   3. Euclidean
#   4. Manhattan
#
# Dasar evaluasi:
#   - seluruh produk menjadi query
#   - Ground Truth = Brand + Flavor + Volume
#   - K evaluasi = 5
#
# Komponen Score Akhir:
#   Average Similarity : 20%
#   Precision@5        : 35%
#   Recall@5           : 15%
#   F1-Score@5         : 15%
#   MRR                : 10%
#   Runtime            : 3%
#   Memory             : 2%
#
# Untuk Runtime dan Memory:
#   semakin kecil = semakin baik
#   sehingga digunakan normalisasi cost:
#       (max - x) / (max - min)
# ==========================================================


# ==========================================================
# FOLDER / FILE
# ==========================================================

BASE_FOLDER = r"C:\skripsi rais\perhitungan similarity"

EVALUATION_FILE = os.path.join(
    BASE_FOLDER,
    "hasil",
    "25_Evaluation_Method.xlsx"
)

# Sesuaikan dengan file Average Similarity yang benar.
# Dari kode lama yang Anda upload, file yang digunakan adalah:
AVERAGE_FILE = os.path.join(
    BASE_FOLDER,
    "hasil",
    "23_Average_Similarity.xlsx"
)

OUTPUT_FILE = os.path.join(
    BASE_FOLDER,
    "hasil",
    "26_Perbandingan_Metode.xlsx"
)


# ==========================================================
# PARAMETER
# ==========================================================

K_EVALUASI = 5

METODE = [
    "Cosine",
    "Jaccard",
    "Euclidean",
    "Manhattan"
]

BOBOT = {
    "Average Similarity": 0.20,
    "Precision@5": 0.35,
    "Recall@5": 0.15,
    "F1-Score@5": 0.15,
    "MRR": 0.10,
    "Runtime": 0.03,
    "Memory": 0.02
}


# ==========================================================
# VALIDASI BOBOT
# ==========================================================

if not np.isclose(sum(BOBOT.values()), 1.0):
    raise ValueError(
        "Total bobot harus sama dengan 1.0."
    )


# ==========================================================
# HAPUS OUTPUT LAMA
# ==========================================================

print("\n" + "=" * 80)
print("MENGHAPUS FILE HASIL LAMA")
print("=" * 80)

if os.path.exists(OUTPUT_FILE):
    os.remove(OUTPUT_FILE)
    print("✓ Output lama dihapus :", OUTPUT_FILE)
else:
    print("✓ Tidak ada output lama")


# ==========================================================
# VALIDASI FILE
# ==========================================================

if not os.path.exists(EVALUATION_FILE):
    raise FileNotFoundError(
        "File tidak ditemukan:\n" + EVALUATION_FILE
    )

if not os.path.exists(AVERAGE_FILE):
    raise FileNotFoundError(
        "File tidak ditemukan:\n" + AVERAGE_FILE
    )


# ==========================================================
# MEMBACA DATA
# ==========================================================

print("\n" + "=" * 80)
print("MEMBACA DATA")
print("=" * 80)

df_eval = pd.read_excel(EVALUATION_FILE)
df_avg = pd.read_excel(AVERAGE_FILE)

print("\nKolom Evaluation:")
print(list(df_eval.columns))

print("\nKolom Average Similarity:")
print(list(df_avg.columns))


# ==========================================================
# NORMALISASI NAMA METODE
# ==========================================================

df_eval["Metode"] = (
    df_eval["Metode"]
    .astype(str)
    .str.strip()
    .str.replace(" Similarity", "", regex=False)
)

df_avg["Metode"] = (
    df_avg["Metode"]
    .astype(str)
    .str.strip()
    .str.replace(" Similarity", "", regex=False)
)


print(
    "\nMetode pada Evaluation:",
    df_eval["Metode"].dropna().unique().tolist()
)

print(
    "Metode pada Average Similarity:",
    df_avg["Metode"].dropna().unique().tolist()
)


# ==========================================================
# VALIDASI KOLOM ASLI 25_Evaluation_Method.xlsx
# ==========================================================
#
# INI BAGIAN YANG MEMPERBAIKI ERROR SEBELUMNYA.
#
# File 25 menghasilkan:
#   Runtime Evaluasi (s)
#   Memory (MB)
#
# Bukan:
#   Runtime(s)
#   Memory(MB)
# ==========================================================

kolom_eval_wajib = [
    "Metode",
    "k",
    "Jumlah Produk",
    "Jumlah Query",
    "Jumlah Query Dataset",
    "Jumlah Produk Relevan",
    "Precision@k",
    "Recall@k",
    "F1-Score",
    "MRR",
    "Runtime Evaluasi (s)",
    "Memory (MB)"
]

kolom_avg_wajib = [
    "Metode",
    "Average Similarity"
]

missing_eval = [
    kolom
    for kolom in kolom_eval_wajib
    if kolom not in df_eval.columns
]

if missing_eval:
    raise ValueError(
        "Kolom berikut tidak ditemukan pada "
        "25_Evaluation_Method.xlsx:\n"
        + str(missing_eval)
        + "\n\nKolom tersedia:\n"
        + str(list(df_eval.columns))
    )

missing_avg = [
    kolom
    for kolom in kolom_avg_wajib
    if kolom not in df_avg.columns
]

if missing_avg:
    raise ValueError(
        "Kolom berikut tidak ditemukan pada "
        "Average Similarity:\n"
        + str(missing_avg)
        + "\n\nKolom tersedia:\n"
        + str(list(df_avg.columns))
    )


# ==========================================================
# AMBIL HASIL k = 5
# ==========================================================

df_eval_k = df_eval[
    df_eval["k"] == K_EVALUASI
].copy()

if df_eval_k.empty:
    raise ValueError(
        f"Tidak ditemukan hasil evaluasi untuk k={K_EVALUASI}."
    )


# ==========================================================
# VALIDASI 4 METODE
# ==========================================================

metode_eval = set(
    df_eval_k["Metode"].tolist()
)

metode_avg = set(
    df_avg["Metode"].tolist()
)

if metode_eval != set(METODE):
    raise ValueError(
        "Metode pada hasil evaluasi tidak sesuai.\n"
        f"Ditemukan: {sorted(metode_eval)}\n"
        f"Seharusnya: {METODE}"
    )

if not set(METODE).issubset(metode_avg):
    raise ValueError(
        "Ada metode yang tidak ditemukan pada Average Similarity.\n"
        f"Ditemukan: {sorted(metode_avg)}"
    )


# ==========================================================
# PILIH KOLOM AVERAGE SIMILARITY
# ==========================================================

df_avg = df_avg[
    [
        "Metode",
        "Average Similarity"
    ]
].copy()

df_avg = df_avg.drop_duplicates(
    subset=["Metode"]
)


# ==========================================================
# GABUNG DATA
# ==========================================================

df = pd.merge(
    df_eval_k,
    df_avg,
    on="Metode",
    how="inner"
)


if len(df) != len(METODE):
    raise ValueError(
        "Hasil penggabungan tidak menghasilkan "
        "4 metode.\n"
        f"Jumlah baris: {len(df)}"
    )


# ==========================================================
# RENAME KOLOM INTERNAL
# ==========================================================

df = df.rename(
    columns={
        "Precision@k": "Precision@5",
        "Recall@k": "Recall@5",
        "Runtime Evaluasi (s)": "Runtime(s)",
        "Memory (MB)": "Memory(MB)"
    }
)


# ==========================================================
# INFORMASI GROUND TRUTH
# ==========================================================

jumlah_produk = int(
    df["Jumlah Produk"].iloc[0]
)

jumlah_query_dataset = int(
    df["Jumlah Query Dataset"].iloc[0]
)

jumlah_query_relevan = int(
    df["Jumlah Query"].iloc[0]
)

jumlah_query_tanpa_relevan = (
    jumlah_query_dataset
    - jumlah_query_relevan
)

jumlah_produk_relevan = int(
    df["Jumlah Produk Relevan"].iloc[0]
)


# ==========================================================
# VALIDASI KONSISTENSI GROUND TRUTH
# ==========================================================

kolom_konsisten = [
    "Jumlah Produk",
    "Jumlah Query",
    "Jumlah Query Dataset",
    "Jumlah Produk Relevan"
]

for kolom in kolom_konsisten:
    if df[kolom].nunique() != 1:
        raise ValueError(
            f"Nilai {kolom} tidak konsisten antar metode."
        )


print("\n" + "=" * 80)
print("INFORMASI GROUND TRUTH")
print("=" * 80)

print(
    f"Jumlah Produk               : {jumlah_produk}"
)

print(
    f"Jumlah Query Dataset        : {jumlah_query_dataset}"
)

print(
    f"Query dengan Produk Relevan : {jumlah_query_relevan}"
)

print(
    f"Query tanpa Produk Relevan  : {jumlah_query_tanpa_relevan}"
)

print(
    f"Jumlah Produk Relevan       : {jumlah_produk_relevan}"
)

print(
    "Atribut Ground Truth        : Brand + Flavor + Volume"
)

print(
    "Produk query sendiri       : Dikeluarkan"
)

print(
    f"K evaluasi                  : {K_EVALUASI}"
)


# ==========================================================
# FUNGSI NORMALISASI BENEFIT
# ==========================================================

def normalize_benefit(series):
    """
    Benefit:
    semakin besar nilai asli -> semakin baik.

    Min-Max:
        (x - min) / (max - min)
    """

    series = pd.to_numeric(
        series,
        errors="coerce"
    ).astype(float)

    nilai_min = series.min()
    nilai_max = series.max()

    if pd.isna(nilai_min) or pd.isna(nilai_max):
        raise ValueError(
            "Terdapat nilai kosong/tidak valid."
        )

    if np.isclose(
        nilai_max,
        nilai_min
    ):
        return pd.Series(
            1.0,
            index=series.index
        )

    return (
        (series - nilai_min)
        /
        (nilai_max - nilai_min)
    )


# ==========================================================
# FUNGSI NORMALISASI COST
# ==========================================================

def normalize_cost(series):
    """
    Cost:
    semakin kecil nilai asli -> semakin baik.

    Min-Max terbalik:
        (max - x) / (max - min)
    """

    series = pd.to_numeric(
        series,
        errors="coerce"
    ).astype(float)

    nilai_min = series.min()
    nilai_max = series.max()

    if pd.isna(nilai_min) or pd.isna(nilai_max):
        raise ValueError(
            "Terdapat nilai kosong/tidak valid."
        )

    if np.isclose(
        nilai_max,
        nilai_min
    ):
        return pd.Series(
            1.0,
            index=series.index
        )

    return (
        (nilai_max - series)
        /
        (nilai_max - nilai_min)
    )


# ==========================================================
# NORMALISASI
# ==========================================================

df["N_Average Similarity"] = normalize_benefit(
    df["Average Similarity"]
)

df["N_Precision@5"] = normalize_benefit(
    df["Precision@5"]
)

df["N_Recall@5"] = normalize_benefit(
    df["Recall@5"]
)

df["N_F1-Score@5"] = normalize_benefit(
    df["F1-Score"]
)

df["N_MRR"] = normalize_benefit(
    df["MRR"]
)

# Runtime dan Memory adalah cost.
df["N_Runtime"] = normalize_cost(
    df["Runtime(s)"]
)

df["N_Memory"] = normalize_cost(
    df["Memory(MB)"]
)


# ==========================================================
# KONTRIBUSI BOBOT
# ==========================================================

df["Kontribusi Average Similarity"] = (
    df["N_Average Similarity"]
    * BOBOT["Average Similarity"]
)

df["Kontribusi Precision@5"] = (
    df["N_Precision@5"]
    * BOBOT["Precision@5"]
)

df["Kontribusi Recall@5"] = (
    df["N_Recall@5"]
    * BOBOT["Recall@5"]
)

df["Kontribusi F1@5"] = (
    df["N_F1-Score@5"]
    * BOBOT["F1-Score@5"]
)

df["Kontribusi MRR"] = (
    df["N_MRR"]
    * BOBOT["MRR"]
)

df["Kontribusi Runtime"] = (
    df["N_Runtime"]
    * BOBOT["Runtime"]
)

df["Kontribusi Memory"] = (
    df["N_Memory"]
    * BOBOT["Memory"]
)


# ==========================================================
# SCORE AKHIR
# ==========================================================

df["Score_Akhir"] = (
    df["Kontribusi Average Similarity"]
    + df["Kontribusi Precision@5"]
    + df["Kontribusi Recall@5"]
    + df["Kontribusi F1@5"]
    + df["Kontribusi MRR"]
    + df["Kontribusi Runtime"]
    + df["Kontribusi Memory"]
)


# ==========================================================
# RANKING
# ==========================================================

df = df.sort_values(
    by="Score_Akhir",
    ascending=False
).reset_index(drop=True)

df.insert(
    0,
    "Ranking",
    np.arange(1, len(df) + 1)
)


# ==========================================================
# TABEL RANKING
# ==========================================================

ranking_df = df[
    [
        "Ranking",
        "Metode",
        "Average Similarity",
        "Precision@5",
        "Recall@5",
        "F1-Score",
        "MRR",
        "Runtime(s)",
        "Memory(MB)",
        "Score_Akhir"
    ]
].copy()

ranking_df = ranking_df.rename(
    columns={
        "F1-Score": "F1-Score@5"
    }
)


# ==========================================================
# TABEL NORMALISASI
# ==========================================================

normalisasi_df = df[
    [
        "Metode",
        "N_Average Similarity",
        "N_Precision@5",
        "N_Recall@5",
        "N_F1-Score@5",
        "N_MRR",
        "N_Runtime",
        "N_Memory"
    ]
].copy()

normalisasi_df.columns = [
    "Metode",
    "Average Similarity Normalisasi",
    "Precision@5 Normalisasi",
    "Recall@5 Normalisasi",
    "F1-Score@5 Normalisasi",
    "MRR Normalisasi",
    "Runtime Normalisasi",
    "Memory Normalisasi"
]


# ==========================================================
# TABEL KONTRIBUSI
# ==========================================================

kontribusi_df = df[
    [
        "Metode",
        "Kontribusi Average Similarity",
        "Kontribusi Precision@5",
        "Kontribusi Recall@5",
        "Kontribusi F1@5",
        "Kontribusi MRR",
        "Kontribusi Runtime",
        "Kontribusi Memory",
        "Score_Akhir"
    ]
].copy()


# ==========================================================
# TABEL BOBOT
# ==========================================================

bobot_df = pd.DataFrame({
    "Komponen": [
        "Average Similarity",
        "Precision@5",
        "Recall@5",
        "F1-Score@5",
        "MRR",
        "Runtime",
        "Memory"
    ],

    "Bobot": [
        BOBOT["Average Similarity"],
        BOBOT["Precision@5"],
        BOBOT["Recall@5"],
        BOBOT["F1-Score@5"],
        BOBOT["MRR"],
        BOBOT["Runtime"],
        BOBOT["Memory"]
    ],

    "Persentase": [
        "20%",
        "35%",
        "15%",
        "15%",
        "10%",
        "3%",
        "2%"
    ],

    "Arah": [
        "Semakin besar semakin baik",
        "Semakin besar semakin baik",
        "Semakin besar semakin baik",
        "Semakin besar semakin baik",
        "Semakin besar semakin baik",
        "Semakin kecil semakin baik",
        "Semakin kecil semakin baik"
    ]
})


# ==========================================================
# TABEL INFORMASI
# ==========================================================

informasi_df = pd.DataFrame({
    "Parameter": [
        "Jumlah Produk",
        "Jumlah Query Dataset",
        "Query dengan Produk Relevan",
        "Query tanpa Produk Relevan",
        "Jumlah Produk Relevan",
        "Atribut Ground Truth",
        "Definisi Relevan",
        "Produk Query Sendiri",
        "K Evaluasi",
        "Metode"
    ],

    "Nilai": [
        jumlah_produk,
        jumlah_query_dataset,
        jumlah_query_relevan,
        jumlah_query_tanpa_relevan,
        jumlah_produk_relevan,
        "Brand + Flavor + Volume",
        "Brand, Flavor, dan Volume sama",
        "Dikeluarkan dari kandidat",
        K_EVALUASI,
        ", ".join(METODE)
    ]
})


# ==========================================================
# OUTPUT TERMINAL
# ==========================================================

terbaik = df.iloc[0]

print("\n" + "=" * 80)
print("HASIL PERBANDINGAN METODE")
print("=" * 80)

print(
    "\nMetode Terbaik :",
    terbaik["Metode"]
)

print(
    "Score Akhir    :",
    f"{terbaik['Score_Akhir']:.6f}"
)

print(
    "Ranking        :",
    int(terbaik["Ranking"])
)

print("\nRanking akhir:")

print(
    ranking_df.to_string(index=False)
)


# ==========================================================
# SIMPAN EXCEL
# ==========================================================

print("\nMenyimpan hasil...")

os.makedirs(
    os.path.dirname(OUTPUT_FILE),
    exist_ok=True
)

with pd.ExcelWriter(
    OUTPUT_FILE,
    engine="openpyxl"
) as writer:

    ranking_df.to_excel(
        writer,
        sheet_name="Ranking Metode",
        index=False
    )

    df.to_excel(
        writer,
        sheet_name="Perhitungan Lengkap",
        index=False
    )

    normalisasi_df.to_excel(
        writer,
        sheet_name="Normalisasi",
        index=False
    )

    kontribusi_df.to_excel(
        writer,
        sheet_name="Kontribusi Skor",
        index=False
    )

    bobot_df.to_excel(
        writer,
        sheet_name="Bobot Evaluasi",
        index=False
    )

    informasi_df.to_excel(
        writer,
        sheet_name="Informasi Ground Truth",
        index=False
    )


# ==========================================================
# FORMAT EXCEL
# ==========================================================

wb = load_workbook(
    OUTPUT_FILE
)

kolom_desimal = [
    "Average Similarity",
    "Precision@5",
    "Recall@5",
    "F1-Score",
    "F1-Score@5",
    "MRR",
    "Runtime(s)",
    "Memory(MB)",
    "N_Average Similarity",
    "N_Precision@5",
    "N_Recall@5",
    "N_F1-Score@5",
    "N_MRR",
    "N_Runtime",
    "N_Memory",
    "Kontribusi Average Similarity",
    "Kontribusi Precision@5",
    "Kontribusi Recall@5",
    "Kontribusi F1@5",
    "Kontribusi MRR",
    "Kontribusi Runtime",
    "Kontribusi Memory",
    "Score_Akhir"
]

for ws in wb.worksheets:

    # Header
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

    # Format angka
    header = [
        cell.value
        for cell in ws[1]
    ]

    for nama_kolom in kolom_desimal:

        if nama_kolom not in header:
            continue

        idx = header.index(
            nama_kolom
        ) + 1

        for row in ws.iter_rows(
            min_col=idx,
            max_col=idx,
            min_row=2
        ):
            for cell in row:
                if isinstance(
                    cell.value,
                    (int, float)
                ):
                    cell.number_format = "0.000000"

    # Lebar kolom
    for column in ws.columns:

        max_length = 0

        for cell in column:

            value = (
                ""
                if cell.value is None
                else str(cell.value)
            )

            max_length = max(
                max_length,
                len(value)
            )

        ws.column_dimensions[
            column[0].column_letter
        ].width = min(
            max_length + 3,
            45
        )


wb.save(
    OUTPUT_FILE
)


# ==========================================================
# SELESAI
# ==========================================================

print("\n" + "=" * 80)
print("SELESAI")
print("=" * 80)

print(
    "\nFile:",
    OUTPUT_FILE
)

print(
    "\nGround Truth:"
)

print(
    f"- {jumlah_produk} produk digunakan sebagai query"
)

print(
    f"- {jumlah_query_relevan} query memiliki produk relevan"
)

print(
    f"- {jumlah_query_tanpa_relevan} query tidak memiliki produk relevan"
)

print(
    "- Relevansi = Brand + Flavor + Volume"
)

print(
    f"- K evaluasi = {K_EVALUASI}"
)

print(
    "\nMetode terbaik:",
    terbaik["Metode"]
)

print(
    "Score Akhir:",
    f"{terbaik['Score_Akhir']:.6f}"
)