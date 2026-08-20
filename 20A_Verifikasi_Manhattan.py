
import math
import os

import numpy as np
import pandas as pd
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
# ==========================================================
# FILE
# ==========================================================

INFO_FILE = r"C:\skripsi rais\perhitungan similarity\output\04_Informasi_Produk.xlsx"
FEATURE_FILE = r"C:\skripsi rais\perhitungan similarity\output\15_Feature_Matrix.xlsx"
OUTPUT_FILE = r"C:\skripsi rais\perhitungan similarity\hasil\20A_Verifikasi_Manhattan.xlsx"

# ==========================================================
# HAPUS FILE HASIL LAMA
# ==========================================================

print()
print("="*70)
print("MENGHAPUS FILE HASIL LAMA")
print("="*70)

if os.path.exists(OUTPUT_FILE):
    try:
        os.remove(OUTPUT_FILE)
        print(f"✓ Hapus : {os.path.basename(OUTPUT_FILE)}")
    except PermissionError:
        print("ERROR : File Excel masih terbuka.")
        print("Tutup file terlebih dahulu kemudian jalankan kembali.")
        raise SystemExit
else:
    print("Tidak ada file lama.")

print("="*70)
# ==========================================================
# MEMBACA DATA
# ==========================================================

info_df = pd.read_excel(INFO_FILE)

feature_df = pd.read_excel(FEATURE_FILE)
# ==========================================================
# MEMBENTUK FEATURE MATRIX
# ==========================================================

identity_columns = [
    "product_name",
    "brand",
    "flavor",
    "volume"
]
feature_columns = [
    str(col) for col in feature_df.columns
    if str(col) not in identity_columns
]

feature_df.columns = feature_df.columns.map(str)
print("="*70)
print("DAFTAR KOLOM FEATURE")
print("="*70)

for col in feature_columns:
    print(col)
feature_matrix = feature_df[feature_columns].astype(float).to_numpy()
print()
print("="*70)
print("VALIDASI FEATURE MATRIX")
print("="*70)

print("Jumlah Produk :", feature_matrix.shape[0])
print("Jumlah Feature:", feature_matrix.shape[1])
# ==========================================================
# MENGELOMPOKKAN FEATURE BERDASARKAN ATRIBUT
# ==========================================================

tfidf_cols = []
brand_cols = []
flavor_cols = []
volume_cols = []
price_cols = []

for col in feature_columns:

    if col.startswith("Brand_"):
        brand_cols.append(col)

    elif col.startswith("Flavor_"):
        flavor_cols.append(col)

    elif col.startswith("Volume_"):
        volume_cols.append(col)

    elif col == "price_normalisasi":
        price_cols.append(col)

    else:
        tfidf_cols.append(col)
print("\nTFIDF :", len(tfidf_cols))
print("Brand :", brand_cols)
print("Flavor:", flavor_cols)
print("Volume:", volume_cols)
print("Price :", price_cols)
# ==========================================================
# FUNGSI
# ==========================================================

def manhattan_distance(A, B):

    jumlah = 0.0

    for a, b in zip(A, B):

        jumlah += abs(a - b)

    return jumlah
# ==========================================================
# ANALISIS ATRIBUT
# ==========================================================
def analisis_kategori(columns, rowA, rowB):

    aktifA = 0
    aktifB = 0
    berbeda = 0
    jumlah_selisih = 0

    for col in columns:

        a = float(rowA[col])
        b = float(rowB[col])

        if a != 0:
            aktifA += 1

        if b != 0:
            aktifB += 1

        if a != b:
            berbeda += 1

        jumlah_selisih += abs(a - b)

    return {

        "Jumlah Feature": len(columns),

        "Feature Aktif A": aktifA,

        "Feature Aktif B": aktifB,

        "Feature Berbeda": berbeda,

        "Jumlah Selisih Absolut": jumlah_selisih

    }
# ==========================================================
# MENU PEMILIHAN PRODUK
# ==========================================================

while True:

    print()
    print("="*70)
    print("MENU PEMILIHAN PRODUK")
    print("="*70)

    print("1. Cari berdasarkan Nama Produk")
    print("2. Cari berdasarkan Brand")
    print("3. Cari berdasarkan Flavor")
    print("4. Tampilkan Semua Produk")
    print("0. Keluar")

    print()

    menu = input("Pilih Menu : ")

    if menu == "1":

        keyword = input("Masukkan Nama Produk : ").strip().upper()

        hasil = info_df[
            info_df["product_name"]
            .str.upper()
            .str.contains(keyword, na=False)
        ]

    elif menu == "2":

        keyword = input("Masukkan Brand : ").strip().upper()

        hasil = info_df[
            info_df["brand"]
            .str.upper()
            .str.contains(keyword, na=False)
        ]

    elif menu == "3":

        keyword = input("Masukkan Flavor : ").strip().upper()

        hasil = info_df[
            info_df["flavor"]
            .str.upper()
            .str.contains(keyword, na=False)
        ]

    elif menu == "4":

        hasil = info_df.copy()

    elif menu == "0":

        raise SystemExit

    else:

        print("Menu tidak tersedia.")
        continue

    if len(hasil) == 0:

        print()
        print("Data tidak ditemukan.")
        continue

    break
# ==========================================================
# HASIL PENCARIAN
# ==========================================================

print()
print("="*70)
print("HASIL PENCARIAN")
print("="*70)

hasil = hasil.reset_index(drop=False)

print("="*140)
print(
    f"{'No':<4}"
    f"{'Product Name':<50}"
    f"{'Brand':<20}"
    f"{'Flavor':<15}"
    f"{'Volume':<10}"
    f"{'Price':>12}"
)

print("="*140)

for i, row in hasil.iterrows():

    print(
        f"{i+1:<4}"
        f"{str(row['product_name'])[:48]:<50}"
        f"{str(row['brand'])[:18]:<20}"
        f"{str(row['flavor'])[:13]:<15}"
        f"{str(row['volume'])+' ml':<10}"
        f"Rp{int(row['price']):>10,}"
    )

print("="*140)

# ==========================================================
# MEMILIH PRODUK
# ==========================================================

pilihA = int(input(f"Pilih Produk A (1-{len(hasil)}) : ")) - 1
pilihB = int(input(f"Pilih Produk B (1-{len(hasil)}) : ")) - 1

# Ambil index asli produk dari informasi
indexA = hasil.iloc[pilihA]["index"]
indexB = hasil.iloc[pilihB]["index"]


# Ambil baris langsung dari Feature Matrix
rowA = feature_df.iloc[indexA]
rowB = feature_df.iloc[indexB]

# Ambil feature vector
A = rowA[feature_columns].astype(float).to_numpy()
B = rowB[feature_columns].astype(float).to_numpy()

# ==========================================================
# ANALISIS PER ATRIBUT
# ==========================================================

tfidf_stat = analisis_kategori(tfidf_cols, rowA, rowB)

brand_stat = analisis_kategori(brand_cols, rowA, rowB)

flavor_stat = analisis_kategori(flavor_cols, rowA, rowB)

volume_stat = analisis_kategori(volume_cols, rowA, rowB)

price_stat = analisis_kategori(price_cols, rowA, rowB)


# ==========================================================
# TOTAL JUMLAH SELISIH ABSOLUT
# ==========================================================

sum_absolute_diff = (

    tfidf_stat["Jumlah Selisih Absolut"]

    + brand_stat["Jumlah Selisih Absolut"]

    + flavor_stat["Jumlah Selisih Absolut"]

    + volume_stat["Jumlah Selisih Absolut"]

    + price_stat["Jumlah Selisih Absolut"]

)

# ==========================================================
# IDENTITAS PRODUK
# ==========================================================

print()
print("="*70)
print("IDENTITAS PRODUK A")
print("="*70)

print(f"Nama      : {rowA['product_name']}")
print(f"Brand     : {rowA['brand']}")
print(f"Flavor    : {rowA['flavor']}")

infoA = hasil.iloc[pilihA]

print(f"Volume    : {rowA['volume']} ml")
print(f"Harga     : Rp{int(infoA['price']):,}")

print()

print("="*70)
print("IDENTITAS PRODUK B")
print("="*70)

print(f"Nama      : {rowB['product_name']}")
print(f"Brand     : {rowB['brand']}")
print(f"Flavor    : {rowB['flavor']}")

infoB = hasil.iloc[pilihB]

print(f"Volume    : {infoB['volume']} ml")
print(f"Harga     : Rp{int(infoB['price']):,}")
if sum_absolute_diff == 0:

    tfidf_pct = 0
    brand_pct = 0
    flavor_pct = 0
    volume_pct = 0
    price_pct = 0

else:

    tfidf_pct = tfidf_stat["Jumlah Selisih Absolut"] / sum_absolute_diff * 100

    brand_pct = brand_stat["Jumlah Selisih Absolut"] / sum_absolute_diff * 100

    flavor_pct = flavor_stat["Jumlah Selisih Absolut"] / sum_absolute_diff * 100

    volume_pct = volume_stat["Jumlah Selisih Absolut"] / sum_absolute_diff * 100

    price_pct = price_stat["Jumlah Selisih Absolut"] / sum_absolute_diff * 100
# ==========================================================
# PERHITUNGAN MANHATTAN DISTANCE
# ==========================================================

distance = manhattan_distance(A, B)
# ==========================================================
# MANHATTAN SIMILARITY
# ==========================================================

similarity = 1 / (1 + distance)
# ==========================================================
# MEMBUAT DETAIL FEATURE
# ==========================================================

detail = []

for no, (feature, a, b) in enumerate(zip(feature_columns, A, B), start=1):

    selisih = abs(a - b)

    if a != 0 and b != 0:
        ket = "Berkontribusi"

    elif a != 0:
        ket = "Hanya Produk A"

    elif b != 0:
        ket = "Hanya Produk B"

    else:
        ket = "Tidak Aktif"

    detail.append([
        no,
        feature,
        float(a),
        float(b),
        float(selisih),
        ket
    ])
detail_df = pd.DataFrame(
    detail,
    columns=[
        "No",
        "Feature",
        "Produk_A",
        "Produk_B",
        "Selisih_Absolut",
        "Keterangan"
    ]
)
# ==========================================================
# PERHITUNGAN MANUAL MANHATTAN
# ==========================================================

manual = []

jumlah_selisih = 0.0

for no, (feature, a, b) in enumerate(zip(feature_columns, A, B), start=1):

    selisih = abs(a - b)

    jumlah_selisih += selisih

    manual.append([
        no,
        feature,
        round(float(a),6),
        round(float(b),6),
        round(float(selisih),6)
    ])

manual_df = pd.DataFrame(
    manual,
    columns=[
        "No",
        "Feature",
        "Ai",
        "Bi",
        "|Ai-Bi|"
    ]
)

# ==========================================================
# FEATURE AKTIF MANUAL
# ==========================================================

feature_aktif_manual = []

for no, (feature, a, b) in enumerate(zip(feature_columns, A, B), start=1):

    if a != 0 or b != 0:

        selisih = abs(a-b)

        if a != 0 and b != 0:
            status = "Aktif pada Produk A dan Produk B"

        elif a != 0:
            status = "Aktif pada Produk A"

        else:
            status = "Aktif pada Produk B"

        feature_aktif_manual.append([
            no,
            feature,
            round(float(a),6),
            round(float(b),6),
            round(float(selisih),6),
            status
        ])

feature_aktif_manual_df = pd.DataFrame(
    feature_aktif_manual,
    columns=[
        "No",
        "Feature",
        "Ai",
        "Bi",
        "|Ai-Bi|",
        "Status"
    ]
)
feature_aktif_df = detail_df[
    (detail_df["Produk_A"] != 0) |
    (detail_df["Produk_B"] != 0)
].copy()

# ==========================================================
# ANALISIS FEATURE
# ==========================================================

aktifA = 0
aktifB = 0
berbeda = 0
sama = 0

for a, b in zip(A, B):

    if a != 0:
        aktifA += 1

    if b != 0:
        aktifB += 1

    if a == b:
        sama += 1
    else:
        berbeda += 1


# ==========================================================
# RINGKASAN HASIL PENGUJIAN
# ==========================================================

if distance <= 2:
    kategori = "Sangat Dekat"

elif distance <= 5:
    kategori = "Dekat"

elif distance <= 10:
    kategori = "Sedang"

else:
    kategori = "Jauh"


ringkasan = [

    # ======================================================
    # IDENTITAS PRODUK A
    # ======================================================

    ["A. IDENTITAS PRODUK A", ""],

    ["Nama Produk",
    rowA["product_name"]],

    ["Brand",
    rowA["brand"]],

    ["Flavor",
    rowA["flavor"]],

    ["Volume",
    f"{rowA['volume']} ml"],

    ["Harga",
    f"Rp{int(infoA['price']):,}"],


    ["", ""],


    # ======================================================
    # IDENTITAS PRODUK B
    # ======================================================

    ["B. IDENTITAS PRODUK B", ""],

    ["Nama Produk",
    rowB["product_name"]],

    ["Brand",
    rowB["brand"]],

    ["Flavor",
    rowB["flavor"]],

    ["Volume",
    f"{rowB['volume']} ml"],

    ["Harga",
    f"Rp{int(infoB['price']):,}"],


    ["", ""],


    # ======================================================
    # ANALISIS FEATURE
    # ======================================================

    ["C. ANALISIS FEATURE", ""],

    ["Jumlah Feature",
     len(A)],

    ["Feature Aktif Produk A",
     aktifA],

    ["Feature Aktif Produk B",
     aktifB],

    ["Dimensi Berbeda",
     berbeda],

    ["Dimensi Sama",
     sama],


    ["", ""],


    # ======================================================
    # HASIL PERHITUNGAN MANHATTAN
    # ======================================================

    ["D. HASIL PERHITUNGAN MANHATTAN", ""],

    ["Jumlah Selisih Absolut (Σ|Ai−Bi|)",
     round(sum_absolute_diff,6)],

    ["Manhattan Distance",
    round(distance,6)],

    ["Manhattan Similarity",
    round(similarity,6)],

    ["Kategori Jarak",
    kategori]

]

ringkasan_df = pd.DataFrame(
    ringkasan,
    columns=["Keterangan", "Nilai"]
)
# ==========================================================
# PERHITUNGAN MATEMATIKA MANHATTAN DISTANCE
# ==========================================================

matematika = [

    ["Σ|Ai-Bi|", round(jumlah_selisih,6)],

    ["Manhattan Distance", round(distance,6)],

    ["1 + Distance", round(1 + distance,6)],

    ["Manhattan Similarity", round(similarity,6)]

]

matematika_df = pd.DataFrame(
    matematika,
    columns=[
        "Komponen",
        "Nilai"
    ]
)
# ==========================================================
# FEATURE BERKONTRIBUSI
# ==========================================================

feature_kontribusi_df = detail_df[
    detail_df["Selisih_Absolut"] != 0
].copy()
# ==========================================================
# KONTRIBUSI ATRIBUT
# ==========================================================

kontribusi_df = pd.DataFrame({

    "Atribut":[
        "Nama Produk (TF-IDF)",
        "Brand (One-Hot)",
        "Flavor (One-Hot)",
        "Volume (One-Hot)",
        "Harga (Min-Max)"
    ],

    "Jumlah Feature":[
        tfidf_stat["Jumlah Feature"],
        brand_stat["Jumlah Feature"],
        flavor_stat["Jumlah Feature"],
        volume_stat["Jumlah Feature"],
        price_stat["Jumlah Feature"]
    ],

    "Feature Aktif A":[
        tfidf_stat["Feature Aktif A"],
        brand_stat["Feature Aktif A"],
        flavor_stat["Feature Aktif A"],
        volume_stat["Feature Aktif A"],
        price_stat["Feature Aktif A"]
    ],

    "Feature Aktif B":[
        tfidf_stat["Feature Aktif B"],
        brand_stat["Feature Aktif B"],
        flavor_stat["Feature Aktif B"],
        volume_stat["Feature Aktif B"],
        price_stat["Feature Aktif B"]
    ],

    "Dimensi dengan Nilai Berbeda":[

        tfidf_stat["Feature Berbeda"],
        brand_stat["Feature Berbeda"],
        flavor_stat["Feature Berbeda"],
        volume_stat["Feature Berbeda"],
        price_stat["Feature Berbeda"]

],

    "Jumlah Selisih Absolut":[
        tfidf_stat["Jumlah Selisih Absolut"],
        brand_stat["Jumlah Selisih Absolut"],
        flavor_stat["Jumlah Selisih Absolut"],
        volume_stat["Jumlah Selisih Absolut"],
        price_stat["Jumlah Selisih Absolut"]
    ],

    "Kontribusi (%)":[
        round(tfidf_pct,2),
        round(brand_pct,2),
        round(flavor_pct,2),
        round(volume_pct,2),
        round(price_pct,2)
    ]

})

# ==========================================================
# MENYIMPAN HASIL KE EXCEL
# ==========================================================

with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as writer:

    ringkasan_df.to_excel(
        writer,
        sheet_name="Ringkasan",
        index=False
    )

    detail_df.to_excel(
        writer,
        sheet_name="Semua_Feature",
        index=False
    )

    feature_aktif_df.to_excel(
        writer,
        sheet_name="Feature_Aktif",
        index=False
    )

    feature_kontribusi_df.to_excel(
        writer,
        sheet_name="Feature_Berkontribusi",
        index=False
    )

    kontribusi_df.to_excel(
        writer,
        sheet_name="Kontribusi_Atribut",
        index=False
    )
    matematika_df.to_excel(
        writer,
        sheet_name="Perhitungan_Matematika",
        index=False
    )
    manual_df.to_excel(
    writer,
    sheet_name="Perhitungan_Manual",
    index=False
)

    feature_aktif_manual_df.to_excel(
        writer,
        sheet_name="Feature_Aktif_Manual",
        index=False
    )

    
    # ==========================================================
    # FORMAT EXCEL
    # ==========================================================

    workbook = writer.book

    header_fill = PatternFill(
        fill_type="solid",
        fgColor="1F4E78"
    )

    header_font = Font(
        bold=True,
        color="FFFFFF"
    )

    center = Alignment(
        horizontal="center",
        vertical="center"
    )


    for sheet in workbook.sheetnames:

        ws = workbook[sheet]


        # ------------------------------------------------------
        # FORMAT HEADER
        # ------------------------------------------------------

        for cell in ws[1]:

            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = center


        # ------------------------------------------------------
        # FORMAT SECTION PADA RINGKASAN
        # ------------------------------------------------------

        if sheet == "Ringkasan":

            for row in ws.iter_rows():

                nilai = row[0].value

                if isinstance(nilai, str):

                    if nilai.startswith(("A.", "B.", "C.", "D.")):

                        for cell in row:

                            cell.font = Font(
                                bold=True,
                                color="FFFFFF"
                            )

                            cell.fill = PatternFill(
                                fill_type="solid",
                                fgColor="1F4E78"
                            )


        # ------------------------------------------------------
        # FORMAT TOP N REKOMENDASI
        # ------------------------------------------------------

        if sheet == "Top_N_Rekomendasi":

            for row in ws.iter_rows():

                for cell in row:

                    cell.alignment = Alignment(
                        horizontal="center",
                        vertical="center"
                    )


        # ------------------------------------------------------
        # AUTO WIDTH KOLOM
        # ------------------------------------------------------

        for column in ws.columns:

            panjang = 0

            kolom = get_column_letter(
                column[0].column
            )

            for cell in column:

                try:

                    if len(str(cell.value)) > panjang:
                        panjang = len(str(cell.value))

                except:

                    pass


            ws.column_dimensions[kolom].width = min(
                panjang + 3,
                50
            )
        
# ==========================================================
# INFORMASI FEATURE VECTOR
# ==========================================================

print()
print("="*70)
print("KONTRIBUSI ATRIBUT TERHADAP Σ|Ai-Bi|")
print("="*70)

atribut = {

    "Product Name (TF-IDF)": (tfidf_stat, tfidf_pct),

    "Brand One-Hot": (brand_stat, brand_pct),

    "Flavor One-Hot": (flavor_stat, flavor_pct),

    "Volume": (volume_stat, volume_pct),

    "Price": (price_stat, price_pct)

}

for nama, (stat, persen) in atribut.items():

    print()

    print(nama)

    print("-"*50)

    print(f"Jumlah Feature           : {stat['Jumlah Feature']}")

    print(f"Feature Aktif A          : {stat['Feature Aktif A']}")

    print(f"Feature Aktif B          : {stat['Feature Aktif B']}")

    print(f"Dimensi dengan Nilai Berbeda : {stat['Feature Berbeda']}")

    print(f"Jumlah Selisih Absolut   : {stat['Jumlah Selisih Absolut']:.6f}")

    print(f"Kontribusi terhadap Σ|A-B| : {persen:.2f}%")

# ==========================================================
# HASIL VERIFIKASI
# ==========================================================

print()
print("="*70)
print("HASIL VERIFIKASI MANHATTAN SIMILARITY")
print("="*70)

print("Produk A")
print(hasil.iloc[pilihA]["product_name"])

print()

print("Produk B")
print(hasil.iloc[pilihB]["product_name"])

print()

print(f"Jumlah Selisih Absolut : {sum_absolute_diff:.6f}")
print(f"Manhattan Distance     : {distance:.6f}")
print(f"Manhattan Similarity   : {similarity:.6f}")

print()
print()
print("="*70)
print("PERHITUNGAN MANUAL MANHATTAN")
print("="*70)

print()

print(f"Σ|Ai-Bi| = {jumlah_selisih:.6f}")

print()

print("="*70)
print("PERHITUNGAN MANHATTAN DISTANCE")
print("="*70)

print()

print("D = Σ|Ai-Bi|")

print()

print(f"D = {jumlah_selisih:.6f}")

print()

print("="*70)
print("PERHITUNGAN MANHATTAN SIMILARITY")
print("="*70)

print()

print("S = 1 / (1 + D)")

print()

print(f"S = 1 / (1 + {distance:.6f})")

print()

print(f"S = 1 / {1 + distance:.6f}")

print()

print(f"S = {similarity:.6f}")

print()
print("="*70)
print("INTERPRETASI HASIL")
print("="*70)

if similarity >= 0.80:
    interpretasi = "Kedua produk sangat mirip."
elif similarity >= 0.60:
    interpretasi = "Kedua produk memiliki tingkat kemiripan tinggi."
elif similarity >= 0.40:
    interpretasi = "Kedua produk memiliki tingkat kemiripan sedang."
elif similarity >= 0.20:
    interpretasi = "Kedua produk memiliki tingkat kemiripan rendah."
else:
    interpretasi = "Kedua produk memiliki tingkat kemiripan sangat rendah."

print(f"Interpretasi : {interpretasi}")

print()
print("="*70)
print("FILE BERHASIL DISIMPAN")
print("="*70)
print(OUTPUT_FILE)