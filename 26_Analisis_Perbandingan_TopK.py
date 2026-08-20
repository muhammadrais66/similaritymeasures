import os
import pandas as pd
import matplotlib.pyplot as plt
from collections import Counter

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
    r"\hasil\22_Analisis_Perbandingan_TopK.xlsx"
)

GRAFIK_KONSISTENSI = (
    BASE_FOLDER +
    r"\hasil\22_Grafik_Konsistensi_TopK.png"
)

GRAFIK_FREKUENSI = (
    BASE_FOLDER +
    r"\hasil\23_Grafik_Frekuensi_Rekomendasi.png"
)

# ==========================================================
# HAPUS FILE LAMA
# ==========================================================

for file in [
    OUTPUT_FILE,
    GRAFIK_KONSISTENSI,
    GRAFIK_FREKUENSI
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
# ==========================================================
# DATA TOP-K MASING-MASING METODE
# ==========================================================

cosine_df = topk_df[
    [
        "Ranking",
        "Produk Cosine",
        "Brand Cosine",
        "Flavor Cosine",
        "Volume Cosine",
        "Similarity Cosine"
    ]
].copy()

jaccard_df = topk_df[
    [
        "Ranking",
        "Produk Jaccard",
        "Brand Jaccard",
        "Flavor Jaccard",
        "Volume Jaccard",
        "Similarity Jaccard"
    ]
].copy()

euclidean_df = topk_df[
    [
        "Ranking",
        "Produk Euclidean",
        "Brand Euclidean",
        "Flavor Euclidean",
        "Volume Euclidean",
        "Similarity Euclidean"
    ]
].copy()

manhattan_df = topk_df[
    [
        "Ranking",
        "Produk Manhattan",
        "Brand Manhattan",
        "Flavor Manhattan",
        "Volume Manhattan",
        "Similarity Manhattan"
    ]
].copy()
print(topk_df.head())
# ==========================================================
# HITUNG FREKUENSI KEMUNCULAN PRODUK
# ==========================================================

kolom_metode = [
    "Cosine",
    "Jaccard",
    "Euclidean",
    "Manhattan"
]

# Menyesuaikan nama kolom jika masih memakai "Cosine Similarity", dll.
for i, nama in enumerate(kolom_metode):

    if nama not in topk_df.columns:

        kandidat = [
            c for c in topk_df.columns
            if nama.lower() in c.lower()
        ]

        if kandidat:
            kolom_metode[i] = kandidat[0]

print("\nKolom metode:")
print(kolom_metode)

# ==========================================================
# GABUNGKAN SELURUH PRODUK REKOMENDASI
# ==========================================================

semua_produk = []

for kolom in kolom_metode:

    semua_produk.extend(
        topk_df[kolom]
        .dropna()
        .astype(str)
        .tolist()
    )

# ==========================================================
# HITUNG FREKUENSI
# ==========================================================

counter = Counter(semua_produk)

frekuensi_df = pd.DataFrame(

    counter.items(),

    columns=[
        "Produk",
        "Jumlah Metode"
    ]

)

frekuensi_df = frekuensi_df.sort_values(

    by=[
        "Jumlah Metode",
        "Produk"
    ],

    ascending=[
        False,
        True
    ]

).reset_index(drop=True)

print("\nFrekuensi Produk")
print(frekuensi_df)
# ==========================================================
# STATISTIK PERBANDINGAN
# ==========================================================

jumlah_unik = len(frekuensi_df)

jumlah_4 = (frekuensi_df["Jumlah Metode"] == 4).sum()
jumlah_3 = (frekuensi_df["Jumlah Metode"] == 3).sum()
jumlah_2 = (frekuensi_df["Jumlah Metode"] == 2).sum()
jumlah_1 = (frekuensi_df["Jumlah Metode"] == 1).sum()

statistik_df = pd.DataFrame(

    {
        "Statistik": [

            "Jumlah Produk Unik Direkomendasikan",
            "Produk Direkomendasikan oleh 4 Metode",
            "Produk Direkomendasikan oleh 3 Metode",
            "Produk Direkomendasikan oleh 2 Metode",
            "Produk Direkomendasikan oleh 1 Metode"

        ],

        "Nilai": [

            jumlah_unik,
            jumlah_4,
            jumlah_3,
            jumlah_2,
            jumlah_1

        ]
    }

)

print("\nStatistik Perbandingan")
print(statistik_df)
# ==========================================================
# RANKING PRODUK PADA SETIAP METODE
# ==========================================================

ranking_dict = {}

for metode in kolom_metode:

    for ranking, produk in enumerate(
        topk_df[metode].dropna().astype(str),
        start=1
    ):

        if produk not in ranking_dict:
            ranking_dict[produk] = {}

        ranking_dict[produk][metode] = ranking

ranking_df = pd.DataFrame.from_dict(
    ranking_dict,
    orient="index"
)

ranking_df.index.name = "Produk"

ranking_df = ranking_df.reset_index()

ranking_df = ranking_df.rename(
    columns={
        kolom_metode[0]: "Ranking Cosine",
        kolom_metode[1]: "Ranking Jaccard",
        kolom_metode[2]: "Ranking Euclidean",
        kolom_metode[3]: "Ranking Manhattan"
    }
)

ranking_df = ranking_df.fillna("-")


# ==========================================================
# GRAFIK KONSISTENSI TOP-K
# ==========================================================

kategori = [
    "4 Metode",
    "3 Metode",
    "2 Metode",
    "1 Metode"
]

jumlah = [
    jumlah_4,
    jumlah_3,
    jumlah_2,
    jumlah_1
]

plt.figure(figsize=(8,5))

bars = plt.bar(
    kategori,
    jumlah
)

plt.title(
    "Konsistensi Rekomendasi Top-K Antar Metode",
    fontsize=14,
    fontweight="bold"
)

plt.xlabel("Jumlah Metode yang Merekomendasikan")

plt.ylabel("Jumlah Produk")

plt.grid(
    axis="y",
    alpha=0.3
)

for bar in bars:

    tinggi = bar.get_height()

    plt.text(
        bar.get_x() + bar.get_width()/2,
        tinggi,
        str(int(tinggi)),
        ha="center",
        va="bottom",
        fontsize=10
    )

plt.tight_layout()

plt.savefig(
    GRAFIK_KONSISTENSI,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("Output :", GRAFIK_KONSISTENSI)
# ==========================================================
# GRAFIK FREKUENSI PRODUK REKOMENDASI
# ==========================================================

frekuensi_grafik = (
    frekuensi_df
    .sort_values(
        by=["Jumlah Metode", "Produk"],
        ascending=[False, True]
    )
    .reset_index(drop=True)
)

plt.figure(figsize=(12,6))

bars = plt.bar(
    frekuensi_grafik["Produk"],
    frekuensi_grafik["Jumlah Metode"]
)

plt.title(
    "Frekuensi Kemunculan Produk pada Top-K Recommendation",
    fontsize=14,
    fontweight="bold"
)

plt.xlabel("Produk")

plt.ylabel("Jumlah Metode")

plt.xticks(
    rotation=90,
    fontsize=8
)

plt.ylim(0, 4.5)

plt.grid(
    axis="y",
    alpha=0.3
)

for bar in bars:

    tinggi = bar.get_height()

    plt.text(
        bar.get_x() + bar.get_width()/2,
        tinggi,
        str(int(tinggi)),
        ha="center",
        va="bottom",
        fontsize=8
    )

plt.tight_layout()

plt.savefig(
    GRAFIK_FREKUENSI,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("Output :", GRAFIK_FREKUENSI)

# ==========================================================
# ANALISIS KESAMAAN PRODUK ANTAR METODE
# ==========================================================

analisis = []

for _, row in frekuensi_df.iterrows():

    produk = row["Produk"]

    data = {
        "Produk": produk,
        "Cosine": "✓" if produk in topk_df[kolom_metode[0]].astype(str).values else "-",
        "Jaccard": "✓" if produk in topk_df[kolom_metode[1]].astype(str).values else "-",
        "Euclidean": "✓" if produk in topk_df[kolom_metode[2]].astype(str).values else "-",
        "Manhattan": "✓" if produk in topk_df[kolom_metode[3]].astype(str).values else "-",
        "Jumlah Metode": row["Jumlah Metode"]
    }

    analisis.append(data)

analisis_df = pd.DataFrame(analisis)

analisis_df = analisis_df.sort_values(
    by=["Jumlah Metode", "Produk"],
    ascending=[False, True]
).reset_index(drop=True)

print("\nAnalisis Kesamaan")
print(analisis_df)
# ==========================================================
# SIMPAN KE EXCEL
# ==========================================================

with pd.ExcelWriter(
    OUTPUT_FILE,
    engine="openpyxl"
) as writer:

    statistik_df.to_excel(
        writer,
        sheet_name="Statistik_Perbandingan",
        index=False
    )

    frekuensi_df.to_excel(
        writer,
        sheet_name="Frekuensi_Produk",
        index=False
    )

    ranking_df.to_excel(
        writer,
        sheet_name="Ranking_Produk",
        index=False
    )

    analisis_df.to_excel(
        writer,
        sheet_name="Analisis_Kesamaan",
        index=False
    )
    cosine_df.to_excel(
    writer,
    sheet_name="TopK_Cosine",
    index=False
    )

    jaccard_df.to_excel(
        writer,
        sheet_name="TopK_Jaccard",
        index=False
    )

    euclidean_df.to_excel(
        writer,
        sheet_name="TopK_Euclidean",
        index=False
    )

    manhattan_df.to_excel(
        writer,
        sheet_name="TopK_Manhattan",
        index=False
    )
# ==========================================================
# FORMAT EXCEL
# ==========================================================

from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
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

        # Isi tabel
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

print("\n===================================")
print("SELESAI")
print("===================================")
print("Output Excel :", OUTPUT_FILE)
print("Output Grafik :", GRAFIK_KONSISTENSI)
print("Output Grafik :", GRAFIK_FREKUENSI)
print("\nOutput :", OUTPUT_FILE)