import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# ==========================================================
# FOLDER
# ==========================================================

BASE_FOLDER = r"C:\skripsi rais\perhitungan similarity"


FILES = {

    "Cosine Similarity":
    BASE_FOLDER + r"\hasil\17_Cosine_Similarity.xlsx",


    "Jaccard Similarity":
    BASE_FOLDER + r"\hasil\18_Jaccard_Similarity_Matrix.xlsx",


    "Euclidean Similarity":
    BASE_FOLDER + r"\hasil\19_Euclidean_Similarity.xlsx",


    "Manhattan Similarity":
    BASE_FOLDER + r"\hasil\20_Manhattan_Similarity.xlsx"

}



OUTPUT_FILE = (
    BASE_FOLDER +
    r"\hasil\23_Average_Similarity.xlsx"
)



# ==========================================================
# FUNGSI HITUNG AVERAGE
# ==========================================================

def hitung_average(file):


    data = pd.read_excel(file, index_col=0)

    matrix = data.astype(float).values

    np.fill_diagonal(matrix, np.nan)

    nilai = matrix[~np.isnan(matrix)]

    rata_rata = np.mean(nilai)

    std = np.std(nilai)

    return rata_rata, std



# ==========================================================
# PROSES
# ==========================================================

hasil = []


hasil = []

for metode, file in FILES.items():

    print(f"\nMenghitung {metode}")

    mean, std = hitung_average(file)

    hasil.append([
        metode,
        mean,
        std
    ])


# ==========================================================
# OUTPUT
# ==========================================================


df = pd.DataFrame(

    hasil,

    columns=[

        "Metode",
        "Average Similarity",
        "Std Dev"
    
    ]

)

# ==========================================================
# FORMAT 6 DESIMAL
# ==========================================================

df["Average Similarity"] = (
    df["Average Similarity"]
    .round(6)
)

df = df.sort_values(
    "Average Similarity",
    ascending=False
)

df["Std Dev"] = df["Std Dev"].round(6)

df.to_excel(
    OUTPUT_FILE,
    index=False
)
# ==========================================================
# HAPUS FILE LAMA
# ==========================================================

BOXPLOT_FILE = (
    BASE_FOLDER +
    r"\hasil\24_Boxplot_Distribusi_Similarity.png"
)

if os.path.exists(BOXPLOT_FILE):
    os.remove(BOXPLOT_FILE)
    print("File lama dihapus :", BOXPLOT_FILE)
# ==========================================================
# BOXPLOT PERBANDINGAN DISTRIBUSI SIMILARITY
# ==========================================================

data_boxplot = []
label_boxplot = []

for metode, file in FILES.items():

    data = pd.read_excel(
        file,
        index_col=0
    )

    matrix = data.astype(float).values

    # Hilangkan diagonal
    np.fill_diagonal(
        matrix,
        np.nan
    )

    nilai = matrix[~np.isnan(matrix)]

    data_boxplot.append(nilai)

    label_boxplot.append(
        metode.replace(" Similarity", "")
    )


plt.figure(figsize=(10,6))

box = plt.boxplot(
    data_boxplot,
    showfliers=True,
    patch_artist=True
)

plt.xticks(
    range(1, len(label_boxplot)+1),
    label_boxplot
)

plt.title(
    "Perbandingan Distribusi Nilai Similarity",
    fontsize=14,
    fontweight="bold"
)

plt.xlabel("Metode Similarity")

plt.ylabel("Nilai Similarity")

plt.grid(
    axis="y",
    alpha=0.3
)

BOXPLOT_FILE = (
    BASE_FOLDER +
    r"\hasil\24_Boxplot_Distribusi_Similarity.png"
)

plt.tight_layout()

plt.savefig(
    BOXPLOT_FILE,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("Boxplot :", BOXPLOT_FILE)


print("\n==============================")
print("SELESAI")
print("==============================")

print(df)


print(
    "File:",
    OUTPUT_FILE
)