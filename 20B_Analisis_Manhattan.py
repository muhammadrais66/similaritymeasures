import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import time

start_time = time.time()
# ==========================================================
# FOLDER
# ==========================================================

INPUT_FILE = r"C:\skripsi rais\perhitungan similarity\hasil\20_Manhattan_Similarity.xlsx"
OUTPUT_FOLDER = r"C:\skripsi rais\perhitungan similarity\hasil\20B_Analisis"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ==========================================================
# HAPUS FILE HASIL LAMA
# ==========================================================

print()
print("=" * 70)
print("MENGHAPUS FILE HASIL LAMA")
print("=" * 70)

for file in os.listdir(OUTPUT_FOLDER):

    file_path = os.path.join(
        OUTPUT_FOLDER,
        file
    )

    if os.path.isfile(file_path):

        try:
            os.remove(file_path)
            print(f"✓ Hapus : {file}")

        except Exception as e:
            print(f"✗ Gagal : {file}")
            print(e)

print("Selesai membersihkan folder output")
# ==========================================================
# MEMBACA EUCLIDEAN DISTANCE
# ==========================================================

print("="*70)
print("MEMBACA MANHATTAN SIMILARITY")
print("="*70)

df = pd.read_excel(
    INPUT_FILE,
    index_col=0
)
IDENTITAS_FILE = r"C:\skripsi rais\perhitungan similarity\output\15_Feature_Matrix.xlsx"

identitas = pd.read_excel(IDENTITAS_FILE)
manhattan_matrix = df.to_numpy(dtype=float)
# ==========================================================
# VALIDASI MATRIX
# ==========================================================

print()
print("VALIDASI MATRIX")

if np.isnan(manhattan_matrix).any():
    raise ValueError("Matrix mengandung NaN")

if np.min(manhattan_matrix) < 0:
    raise ValueError("Similarity kurang dari 0")

if np.max(manhattan_matrix) > 1:
    raise ValueError("Similarity lebih dari 1")

print("✓ Matrix Valid")
jumlah_produk = manhattan_matrix.shape[0]
print()
print("Jumlah Produk :", jumlah_produk)
print("Ukuran Matrix :", manhattan_matrix.shape)

# ==========================================================
# FUNGSI MENGAMBIL NILAI SIMILARITY
# ==========================================================

def ambil_nilai_similarity(matrix):
    mask = np.triu(
        np.ones_like(matrix, dtype=bool),
        k=1
    )

    return matrix[mask]

# ==========================================================
# FUNGSI STATISTIK
# ==========================================================

def hitung_statistik(matrix):
    mask = np.triu(
        np.ones_like(matrix, dtype=bool),
        k=1
    )

    nilai = matrix[mask]

    statistik = {

        "Jumlah Produk": matrix.shape[0],
        "Jumlah Pasangan": len(nilai),
        "Minimum": np.min(nilai),
        "Maksimum": np.max(nilai),
        "Mean": np.mean(nilai),
        "Median": np.median(nilai),
        "Standar Deviasi": np.std(nilai),
        "Variance": np.var(nilai),
        "Quartile 1": np.percentile(nilai,25),
        "Quartile 3": np.percentile(nilai,75),
        "Range": np.max(nilai)-np.min(nilai),
        "Skewness": pd.Series(nilai).skew(),
        "Kurtosis": pd.Series(nilai).kurt()
    }

    return statistik, nilai
statistik, nilai_similarity = hitung_statistik(
    manhattan_matrix
)

# ==========================================================
# MENGAMBIL NILAI TANPA DIAGONAL
# ==========================================================

nilai_similarity = ambil_nilai_similarity(
    manhattan_matrix
)

jumlah_pasangan = len(nilai_similarity)

# ==========================================================
# MENAMPILKAN HASIL
# ==========================================================

print()

print("="*70)
print("STATISTIK MANHATTAN SIMILARITY")
print("="*70)

for nama, nilai in statistik.items():
    if isinstance(nilai, (int, np.integer)):
        print(f"{nama:20} : {nilai}")

    else:
        print(f"{nama:20} : {float(nilai):.6f}")

# ==========================================================
# SIMPAN STATISTIK
# ==========================================================

statistik_df = pd.DataFrame(
    statistik.items(),
    columns=[
        "Statistik",
        "Nilai"
    ]

)

output_file = os.path.join(
    OUTPUT_FOLDER,
    "01_Statistik_Manhattan.xlsx"
)

statistik_df.to_excel(
    output_file,
    index=False
)

print()

print("Output :", output_file)

# ==========================================================
# DISTRIBUSI EUCLIDEAN DISTANCE
# ==========================================================

print()
print("="*70)
print("DISTRIBUSI MANHATTAN SIMILARITY")
print("="*70)

bins = np.linspace(
    np.min(nilai_similarity),
    np.max(nilai_similarity),
    11
)

jumlah, batas = np.histogram(
    nilai_similarity,
    bins=bins
)
distribusi_df = pd.DataFrame({

    "Interval Awal": batas[:-1],
    "Interval Akhir": batas[1:],
    "Jumlah Pasangan": jumlah

})

distribusi_df["Persentase (%)"] = (
    distribusi_df["Jumlah Pasangan"]
    / jumlah_pasangan
    * 100
)
print()

print(distribusi_df)

output_distribusi = os.path.join(
    OUTPUT_FOLDER,
    "02_Distribusi_Manhattan.xlsx"
)

distribusi_df.to_excel(
    output_distribusi,
    index=False
)

print()
print("Output Distribusi :", output_distribusi)

print()
print("="*70)
print("TOP-K RECOMMENDATION")
print("="*70)

produk_index = int(input(f"Pilih Produk (1-{jumlah_produk}) : ")) - 1

if produk_index < 0 or produk_index >= jumlah_produk:
    raise ValueError("Produk tidak ditemukan.")

similarity = manhattan_matrix[produk_index].copy()

# Hilangkan produk yang sedang dipilih
similarity[produk_index] = -1

top_k = 10

ranking = np.argsort(similarity)[::-1][:top_k]

hasil_topk = pd.DataFrame({

    "Ranking": range(1, top_k + 1),
    "Nama Produk": identitas.loc[ranking, "product_name"].values,
    "Brand": identitas.loc[ranking, "brand"].values,
    "Flavor": identitas.loc[ranking, "flavor"].values,
    "Volume": identitas.loc[ranking, "volume"].values,
    "Similarity": np.round(similarity[ranking], 6)

})

hasil_topk["Similarity (%)"] = (
    hasil_topk["Similarity"] * 100
).round(2)

hasil_topk["Similarity"] = hasil_topk["Similarity"].round(6)
print()
print("Produk Dipilih :")
print(df.index[produk_index])

print()
print(hasil_topk)
output_topk = os.path.join(
    OUTPUT_FOLDER,
    "03_Top10_Manhattan.xlsx"
)
hasil_topk.to_excel(
    output_topk,
    index=False
)

print()
print("Output Top-K :", output_topk)
# ==========================================================
# RANKING LENGKAP
# ==========================================================

print()
print("=" * 70)
print("MEMBUAT RANKING LENGKAP")
print("=" * 70)

# Ambil seluruh similarity
ranking_semua = np.argsort(similarity)[::-1]

# Hapus produk yang sedang dipilih
ranking_semua = ranking_semua[
    ranking_semua != produk_index]

ranking_df = pd.DataFrame({

    "Ranking": range(1, len(ranking_semua) + 1),
    "Nama Produk": identitas.loc[ranking_semua, "product_name"].values,
    "Brand": identitas.loc[ranking_semua, "brand"].values,
    "Flavor": identitas.loc[ranking_semua, "flavor"].values,
    "Volume": identitas.loc[ranking_semua, "volume"].values,
    "Similarity": np.round(
        similarity[ranking_semua],
        6
    )
})
output_ranking = os.path.join(
    OUTPUT_FOLDER,
    "05_Ranking_Lengkap_Manhattan.xlsx"
)
ranking_df.to_excel(
    output_ranking,
    index=False
)
print("Output Ranking :", output_ranking)
end_time = time.time()
running_time = end_time - start_time
# ==========================================================
# SUMMARY ANALISIS COSINE
# ==========================================================
print()
print("=" * 70)
print("MEMBUAT SUMMARY ANALISIS")
print("=" * 70)

summary_df = pd.DataFrame({

    "Parameter": [

        "Jumlah Produk",
        "Jumlah Feature",
        "Jumlah Pasangan",
        "Minimum Similarity",
        "Maximum Similarity",
        "Mean Similarity",
        "Median Similarity",
        "Standar Deviasi",
        "Variance",
        "Quartile 1",
        "Quartile 3",
        "Range",
        "Skewness",
        "Kurtosis",
        "Running Time (detik)",
        "Kompleksitas"
    ],

    "Nilai": [

        jumlah_produk,
        identitas.shape[1]-4,
        jumlah_pasangan,
        statistik["Minimum"],
        statistik["Maksimum"],
        statistik["Mean"],
        statistik["Median"],
        statistik["Standar Deviasi"],
        statistik["Variance"],
        statistik["Quartile 1"],
        statistik["Quartile 3"],
        statistik["Range"],
        statistik["Skewness"],
        statistik["Kurtosis"],
        round(running_time,4),
        "O(n²)"
    ]

})

output_summary = os.path.join(
    OUTPUT_FOLDER,
    "06_Summary_Manhattan.xlsx"

)

summary_df.to_excel(
    output_summary,
    index=False

)

print("Output Summary :", output_summary)
# ==========================================================
# INTERPRETASI OTOMATIS
# ==========================================================

print()
print("=" * 70)
print("MEMBUAT INTERPRETASI HASIL")
print("=" * 70)

interpretasi = []
interpretasi.append("ANALISIS COSINE SIMILARITY")
interpretasi.append("=" * 60)
interpretasi.append("")

interpretasi.append(f"Jumlah Produk               : {jumlah_produk}")
interpretasi.append(f"Jumlah Pasangan             : {jumlah_pasangan}")
interpretasi.append(f"Jumlah Feature              : {identitas.shape[1]-4}")
interpretasi.append("")

interpretasi.append("STATISTIK")
interpretasi.append("-" * 60)

for nama, nilai in statistik.items():
    if isinstance(nilai, (int, np.integer)):
        interpretasi.append(f"{nama:<25}: {nilai}")
    else:
        interpretasi.append(f"{nama:<25}: {float(nilai):.6f}")

interpretasi.append("")
interpretasi.append("INTERPRETASI")
interpretasi.append("-" * 60)

if statistik["Mean"] < 0.20:

    interpretasi.append(
        "- Rata-rata Manhattan Similarity masih rendah sehingga sebagian besar pasangan produk memiliki tingkat kemiripan yang rendah."
    )

elif statistik["Mean"] < 0.50:

    interpretasi.append(
        "- Rata-rata Manhattan Similarity berada pada tingkat sedang sehingga terdapat beberapa kelompok produk yang memiliki kemiripan."
    )

else:

    interpretasi.append(
        "- Rata-rata Manhattan Similarity tinggi sehingga sebagian besar produk memiliki karakteristik yang mirip."
    )
if statistik["Skewness"] > 1:
    interpretasi.append(
        "- Distribusi sangat miring ke kanan (positively skewed). Mayoritas pasangan produk memiliki similarity rendah."
    )
elif statistik["Skewness"] > 0:
    interpretasi.append(
        "- Distribusi sedikit miring ke kanan."
    )
else:

    interpretasi.append(
        "- Distribusi relatif simetris."
    )

if statistik["Kurtosis"] > 3:
    interpretasi.append(
    "Metode Manhattan Similarity berhasil menghasilkan rekomendasi produk berdasarkan kemiripan fitur menggunakan pendekatan Content-Based Recommendation."
)

else:
    interpretasi.append(
        "Semakin besar nilai Manhattan Similarity, semakin tinggi tingkat kemiripan antar produk."
    )

interpretasi.append("")
interpretasi.append("TOP RECOMMENDATION")
interpretasi.append("-" * 60)
interpretasi.append(
    f"Produk yang dianalisis : {identitas.loc[produk_index,'product_name']}"
)

interpretasi.append("")
interpretasi.append("Lima rekomendasi terbaik:")

for i in range(5):

    interpretasi.append(

        f"{i+1}. {hasil_topk.iloc[i]['Nama Produk']} "
        f"(Similarity = {hasil_topk.iloc[i]['Similarity']:.6f})"

    )

interpretasi.append("")
interpretasi.append("KESIMPULAN")
interpretasi.append("-" * 60)
interpretasi.append(
    "Metode Euclidean Similarity berhasil menghasilkan rekomendasi produk berdasarkan kemiripan fitur menggunakan pendekatan Content-Based Recommendation."
)

interpretasi.append(
    "Semakin besar nilai Euclidean Similarity, semakin tinggi tingkat kemiripan antar produk."
)

interpretasi.append(
    f"Proses analisis selesai dalam {running_time:.4f} detik."
)

output_interpretasi = os.path.join(
    OUTPUT_FOLDER,
    "07_Interpretasi_Manhattan.txt"

)

with open(
    output_interpretasi,
    "w",
    encoding="utf-8"
) as f:

    f.write("\n".join(interpretasi))

print("Output Interpretasi :", output_interpretasi)
print()
print("="*70)
print("MEMBUAT HISTOGRAM")
print("="*70)

plt.figure(figsize=(10,6))
plt.hist(
    nilai_similarity,
    bins=20,
    edgecolor="black"

)
plt.axvline(

    np.mean(nilai_similarity),
    color="red",
    linestyle="--",
    linewidth=2,
    label="Mean"

)

plt.legend()
plt.title("Distribusi Manhattan Similarity")
plt.xlabel("Produk")
plt.ylabel("Produk")
plt.xlabel("Similarity")
plt.ylabel("Jumlah Pasangan")
plt.grid(alpha=0.3)

histogram_file = os.path.join(
    OUTPUT_FOLDER,
    "Histogram_Manhattan.png"
)

plt.savefig(
    histogram_file,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("Histogram :", histogram_file)
print("Jumlah Data :", len(nilai_similarity))
print()
print("="*70)
print("MEMBUAT HEATMAP")
print("="*70)

plt.figure(figsize=(8,8))

plt.imshow(
    manhattan_matrix[:100, :100],
    aspect="auto",
    cmap="viridis"
)

plt.colorbar()
plt.title("Heatmap Manhattan Similarity (100 x 100)")
plt.xlabel("Produk")
plt.ylabel("Produk")

heatmap_file = os.path.join(
    OUTPUT_FOLDER,
    "Heatmap_Manhattan.png"
)

plt.savefig(
    heatmap_file,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("Heatmap :", heatmap_file)
print("Ukuran Heatmap : 100 x 100")


kompleksitas_df = pd.DataFrame({

    "Parameter":[

        "Jumlah Produk",
        "Jumlah Feature",
        "Jumlah Pasangan",
        "Running Time (detik)",
        "Kompleksitas"

    ],

    "Nilai":[
        jumlah_produk,
        manhattan_matrix.shape[1],
        jumlah_pasangan,
        running_time,

        "O(n²)"

    ]

})
output_kompleksitas = os.path.join(
    OUTPUT_FOLDER,
    "04_Kompleksitas_Manhattan.xlsx"
)

kompleksitas_df.to_excel(
    output_kompleksitas,
    index=False
)

print()
print("="*70)
print("KOMPLEKSITAS")
print("="*70)

print(f"Running Time : {running_time:.4f} detik")
print("Kompleksitas : O(n²)")

print()
print("Output Kompleksitas :", output_kompleksitas)
print()
print("="*70)
print("ANALISIS MANHATTAN SIMILARITY SELESAI")
print("="*70)

print("Output Folder :")
print(OUTPUT_FOLDER)
print()

print("="*70)
print("FILE YANG BERHASIL DIBUAT")
print("="*70)

print("01_Statistik_Manhattan.xlsx")
print("02_Distribusi_Manhattan.xlsx")
print("03_Top10_Manhattan.xlsx")
print("04_Kompleksitas_Manhattan.xlsx")
print("05_Ranking_Lengkap_Manhattan.xlsx")
print("06_Summary_Manhattan.xlsx")
print("07_Interpretasi_Manhattan.txt")
print("Histogram_Manhattan.png")
print("Heatmap_Manhattan.png")