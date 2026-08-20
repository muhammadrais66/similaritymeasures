import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from scipy.stats import spearmanr

# ==========================================================
# FOLDER
# ==========================================================

BASE_FOLDER = r"C:\skripsi rais\perhitungan similarity"

INPUT_FILE = (
    BASE_FOLDER +
    r"\hasil\21_Perbandingan_TopK\01_Hasil_Perbandingan_TopK.xlsx"
)

OUTPUT_FILE = (
    BASE_FOLDER +
    r"\hasil\27_Korelasi_Ranking.xlsx"
)

GRAFIK_FILE = (
    BASE_FOLDER +
    r"\hasil\27_Heatmap_Korelasi_Ranking.png"
)

# ==========================================================
# HAPUS FILE LAMA
# ==========================================================

for file in [
    OUTPUT_FILE,
    GRAFIK_FILE
]:

    if os.path.exists(file):
        os.remove(file)
        print("File lama dihapus :", file)
# ==========================================================
# BACA DATA
# ==========================================================

topk_df = pd.read_excel(
    INPUT_FILE,
    sheet_name="TopK_Perbandingan"
)

print(topk_df.head())

# ==========================================================
# DATA RANKING
# ==========================================================

ranking_df = pd.DataFrame({

    "Cosine":
    topk_df["Produk Cosine"],

    "Jaccard":
    topk_df["Produk Jaccard"],

    "Euclidean":
    topk_df["Produk Euclidean"],

    "Manhattan":
    topk_df["Produk Manhattan"]

})

print("\nRanking")
print(ranking_df)

# ==========================================================
# MEMBENTUK RANKING NUMERIK
# ==========================================================

# Seluruh produk unik yang muncul
produk_unik = sorted(set(

    topk_df["Produk Cosine"].tolist() +
    topk_df["Produk Jaccard"].tolist() +
    topk_df["Produk Euclidean"].tolist() +
    topk_df["Produk Manhattan"].tolist()

))

ranking_numeric = pd.DataFrame(

    index=produk_unik,

    columns=[
        "Cosine",
        "Jaccard",
        "Euclidean",
        "Manhattan"
    ]

)

# Cosine
for rank, produk in enumerate(
    topk_df["Produk Cosine"],
    start=1
):
    ranking_numeric.loc[
        produk,
        "Cosine"
    ] = rank

# Jaccard
for rank, produk in enumerate(
    topk_df["Produk Jaccard"],
    start=1
):
    ranking_numeric.loc[
        produk,
        "Jaccard"
    ] = rank

# Euclidean
for rank, produk in enumerate(
    topk_df["Produk Euclidean"],
    start=1
):
    ranking_numeric.loc[
        produk,
        "Euclidean"
    ] = rank

# Manhattan
for rank, produk in enumerate(
    topk_df["Produk Manhattan"],
    start=1
):
    ranking_numeric.loc[
        produk,
        "Manhattan"
    ] = rank

# Produk yang tidak muncul diberi ranking terakhir
ranking_numeric = ranking_numeric.fillna(6)
ranking_numeric = ranking_numeric.apply(
    pd.to_numeric,
    errors="coerce"
).fillna(6).astype(int)

print("\nRanking Numerik")
print(ranking_numeric)
# ==========================================================
# KORELASI SPEARMAN
# ==========================================================

metode = [
    "Cosine",
    "Jaccard",
    "Euclidean",
    "Manhattan"
]

korelasi = pd.DataFrame(
    index=metode,
    columns=metode,
    dtype=float
)

pvalue = pd.DataFrame(
    index=metode,
    columns=metode,
    dtype=float
)

for m1 in metode:

    for m2 in metode:

        rho, p = spearmanr(
            ranking_numeric[m1],
            ranking_numeric[m2]
        )

        korelasi.loc[m1, m2] = rho
        pvalue.loc[m1, m2] = p

korelasi = korelasi.round(6)
pvalue = pvalue.round(6)

print("\n==============================")
print("Matriks Korelasi Spearman")
print("==============================")
print(korelasi)

print("\n==============================")
print("P-Value")
print("==============================")
print(pvalue)
# ==========================================================
# INTERPRETASI KORELASI
# ==========================================================

def interpretasi_korelasi(r):

    r = abs(r)

    if r >= 0.80:
        return "Sangat Kuat"

    elif r >= 0.60:
        return "Kuat"

    elif r >= 0.40:
        return "Sedang"

    elif r >= 0.20:
        return "Lemah"

    else:
        return "Sangat Lemah"


interpretasi = []

for i in metode:

    for j in metode:

        if i == j:
            continue

        interpretasi.append({

            "Metode 1": i,

            "Metode 2": j,

            "Koefisien Spearman":
            round(korelasi.loc[i, j], 6),

            "P-Value":
            round(pvalue.loc[i, j], 6),

            "Interpretasi":
            interpretasi_korelasi(
                korelasi.loc[i, j]
            )

        })

interpretasi_df = pd.DataFrame(
    interpretasi
)

print("\n==============================")
print("Interpretasi Korelasi")
print("==============================")
print(interpretasi_df)
# ==========================================================
# RINGKASAN STATISTIK KORELASI
# ==========================================================

nilai_korelasi = []

for i in range(len(metode)):

    for j in range(i + 1, len(metode)):

        nilai_korelasi.append(
            korelasi.iloc[i, j]
        )

nilai_korelasi = np.array(
    nilai_korelasi
)

ringkasan_df = pd.DataFrame({

    "Statistik": [

        "Jumlah Pasangan Metode",
        "Rata-rata Korelasi",
        "Median",
        "Standar Deviasi",
        "Minimum",
        "Maksimum"

    ],

    "Nilai": [

        len(nilai_korelasi),

        np.mean(nilai_korelasi),

        np.median(nilai_korelasi),

        np.std(nilai_korelasi),

        np.min(nilai_korelasi),

        np.max(nilai_korelasi)

    ]

})

ringkasan_df["Nilai"] = (
    ringkasan_df["Nilai"]
    .round(6)
)

print("\nRingkasan Statistik Korelasi")
print(ringkasan_df)
# ==========================================================
# SIMPAN KE EXCEL
# ==========================================================

with pd.ExcelWriter(
    OUTPUT_FILE,
    engine="openpyxl"
) as writer:

    # -----------------------------------------
    # Sheet 1
    # -----------------------------------------
    ranking_numeric.to_excel(
        writer,
        sheet_name="Ranking_Data"
    )

    # -----------------------------------------
    # Sheet 2
    # -----------------------------------------
    korelasi.to_excel(
        writer,
        sheet_name="Matriks_Spearman"
    )

    # -----------------------------------------
    # Sheet 3
    # -----------------------------------------
    pvalue.to_excel(
        writer,
        sheet_name="P_Value"
    )

    # -----------------------------------------
    # Sheet 4
    # -----------------------------------------
    interpretasi_df.to_excel(
        writer,
        sheet_name="Interpretasi",
        index=False
    # -----------------------------------------
    # Sheet 5
    # -----------------------------------------
    )
    ringkasan_df.to_excel(
    writer,
    sheet_name="Ringkasan",
    index=False
)

print("\n===================================")
print("SELESAI MENYIMPAN EXCEL")
print("===================================")
print("Output :", OUTPUT_FILE)
# ==========================================================
# FORMAT EXCEL
# ==========================================================

from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.styles import Border, Side, Alignment
from openpyxl.utils import get_column_letter

wb = load_workbook(OUTPUT_FILE)

header_fill = PatternFill(
    fill_type="solid",
    fgColor="1F4E78"
)

header_font = Font(
    bold=True,
    color="FFFFFF"
)

thin = Side(
    border_style="thin",
    color="000000"
)

border = Border(
    left=thin,
    right=thin,
    top=thin,
    bottom=thin
)

for ws in wb.worksheets:

    # Freeze Pane
    ws.freeze_panes = "A2"

    # Auto Filter
    ws.auto_filter.ref = ws.dimensions

    # Header
    for cell in ws[1]:

        cell.fill = header_fill
        cell.font = header_font
        cell.border = border

        cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

    # Isi
    for row in ws.iter_rows(min_row=2):

        for cell in row:

            cell.border = border

            cell.alignment = Alignment(
                vertical="center"
            )

    # Auto Width
    for column_cells in ws.columns:

        panjang = 0

        huruf = get_column_letter(
            column_cells[0].column
        )

        for cell in column_cells:

            try:

                if len(str(cell.value)) > panjang:

                    panjang = len(str(cell.value))

            except:
                pass

        ws.column_dimensions[huruf].width = panjang + 3

wb.save(OUTPUT_FILE)

print("Format Excel selesai.")
# ==========================================================
# HEATMAP KORELASI SPEARMAN
# ==========================================================

plt.figure(figsize=(8, 6))

plt.imshow(
    korelasi.values,
    interpolation="nearest",
    aspect="auto"
)

plt.colorbar(
    label="Koefisien Spearman"
)

plt.xticks(
    range(len(metode)),
    metode,
    rotation=45
)

plt.yticks(
    range(len(metode)),
    metode
)

plt.title(
    "Heatmap Korelasi Ranking Antar Metode",
    fontsize=14,
    fontweight="bold"
)

# ==========================================================
# TAMPILKAN NILAI DI SETIAP SEL
# ==========================================================

for i in range(len(metode)):

    for j in range(len(metode)):

        plt.text(
            j,
            i,
            f"{korelasi.iloc[i,j]:.3f}",
            ha="center",
            va="center",
            fontsize=11,
            fontweight="bold",
            color="white" if abs(korelasi.iloc[i,j]) > 0.60 else "black"
        )

plt.tight_layout()

plt.savefig(
    GRAFIK_FILE,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("Output :", GRAFIK_FILE)