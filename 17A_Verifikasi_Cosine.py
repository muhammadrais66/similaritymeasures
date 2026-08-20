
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

OUTPUT_FILE = r"C:\skripsi rais\perhitungan similarity\hasil\17A_Verifikasi_Cosine.xlsx"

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
    col for col in feature_df.columns
    if col not in identity_columns
]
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

    nama_kolom = str(col)

    if nama_kolom.startswith("Brand_"):
        brand_cols.append(col)

    elif nama_kolom.startswith("Flavor_"):
        flavor_cols.append(col)

    elif nama_kolom.startswith("Volume_"):
        volume_cols.append(col)

    elif nama_kolom == "price_normalisasi":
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

def dot_product(A, B):

    total = 0.0

    for a, b in zip(A, B):
        total += a * b

    return total


def vector_norm(A):

    jumlah = 0.0

    for x in A:
        jumlah += x ** 2

    return math.sqrt(jumlah)


def cosine_similarity_manual(A, B):

    pembilang = 0.0
    jumlah_A = 0.0
    jumlah_B = 0.0


    for k in range(len(A)):

        pembilang += A[k] * B[k]

        jumlah_A += A[k] ** 2

        jumlah_B += B[k] ** 2


    penyebut = math.sqrt(jumlah_A) * math.sqrt(jumlah_B)


    if penyebut == 0:
        return 0


    return pembilang / penyebut

# ==========================================================
# ANALISIS ATRIBUT
# ==========================================================
def analisis_kategori(columns, rowA, rowB):

    aktifA = 0
    aktifB = 0
    kontribusi = 0
    dot = 0

    for col in columns:

        a = float(rowA[col])
        b = float(rowB[col])

        if a != 0:
            aktifA += 1

        if b != 0:
            aktifB += 1

        if a != 0 and b != 0:
            kontribusi += 1

        dot += a * b

    return {

        "Jumlah Feature": len(columns),

        "Feature Aktif A": aktifA,

        "Feature Aktif B": aktifB,

        "Feature Berkontribusi": kontribusi,

        "Dot Product": dot

    }
def analisis_numerik(columns, rowA, rowB):

    aktifA = 0
    aktifB = 0
    kontribusi = 0
    dot = 0

    for col in columns:

        a = float(rowA[col])
        b = float(rowB[col])

        if a != 0:
            aktifA += 1

        if b != 0:
            aktifB += 1

        if a != 0 and b != 0:
            kontribusi += 1

        dot += a * b

    return {

        "Jumlah Feature": len(columns),

        "Feature Aktif A": aktifA,

        "Feature Aktif B": aktifB,

        "Feature Berkontribusi": kontribusi,

        "Dot Product": dot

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

price_stat = analisis_numerik(price_cols, rowA, rowB)


# ==========================================================
# KONTRIBUSI DOT PRODUCT
# ==========================================================

total_dot = (
    tfidf_stat["Dot Product"]
    + brand_stat["Dot Product"]
    + flavor_stat["Dot Product"]
    + volume_stat["Dot Product"]
    + price_stat["Dot Product"]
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
if total_dot == 0:

    tfidf_pct = 0
    brand_pct = 0
    flavor_pct = 0
    volume_pct = 0
    price_pct = 0

else:

    tfidf_pct = tfidf_stat["Dot Product"] / total_dot * 100

    brand_pct = brand_stat["Dot Product"] / total_dot * 100

    flavor_pct = flavor_stat["Dot Product"] / total_dot * 100

    volume_pct = volume_stat["Dot Product"] / total_dot * 100

    price_pct = price_stat["Dot Product"] / total_dot * 100
# ==========================================================
# PERHITUNGAN COSINE SIMILARITY
# ==========================================================

dot = dot_product(A, B)

normA = vector_norm(A)

normB = vector_norm(B)

if normA == 0 or normB == 0:
    cosine = 0
else:
    cosine = dot / (normA * normB)
  
# ==========================================================
# MEMBUAT DETAIL FEATURE
# ==========================================================

detail = []

for no, (feature, a, b) in enumerate(zip(feature_columns, A, B), start=1):

    axb = a * b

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
        float(axb),
        ket
    ])
detail_df = pd.DataFrame(
    detail,
    columns=[
        "No",
        "Feature",
        "Produk_A",
        "Produk_B",
        "A_x_B",
        "Keterangan"
    ]
)

# ==========================================================
# PERHITUNGAN MATEMATIKA MANUAL
# ==========================================================

manual = []

jumlah_dot = 0.0
jumlah_A2 = 0.0
jumlah_B2 = 0.0

for no, (feature, a, b) in enumerate(zip(feature_columns, A, B), start=1):

    a2 = a ** 2
    b2 = b ** 2
    axb = a * b

    jumlah_dot += axb
    jumlah_A2 += a2
    jumlah_B2 += b2

    manual.append([
        no,
        feature,
        float(a),
        float(b),
        float(a2),
        float(b2),
        float(axb)
    ])
# ==========================================================
# RINGKASAN PERHITUNGAN
# ==========================================================

manual.append(["", "", "", "", "", "", ""])
manual.append(["", "RINGKASAN PERHITUNGAN", "", "", "", "", ""])

manual.append([
    "",
    "Σ(Ai×Bi)",
    "",
    "",
    "",
    "",
    float(jumlah_dot)
])

manual.append([
    "",
    "Σ(Ai²)",
    "",
    "",
    "",
    "",
    float(jumlah_A2)
])

manual.append([
    "",
    "Σ(Bi²)",
    "",
    "",
    "",
    "",
    float(jumlah_B2)
])

manual.append([
    "",
    "√Σ(Ai²)",
    "",
    "",
    "",
    "",
    float(normA)
])

manual.append([
    "",
    "√Σ(Bi²)",
    "",
    "",
    "",
    "",
    float(normB)
])

manual.append([
    "",
    "Penyebut",
    "",
    "",
    "",
    "",
    float(normA * normB)
])

manual.append([
    "",
    "Cosine Similarity",
    "",
    "",
    "",
    "",
    float(cosine)
])
manual_df = pd.DataFrame(
    manual,
    columns=[
        "No",
        "Feature",
        "Ai",
        "Bi",
        "Ai²",
        "Bi²",
        "Ai×Bi"
    ]
)
# ==========================================================
# FEATURE AKTIF
# ==========================================================

feature_aktif = []

for no, (feature, a, b) in enumerate(zip(feature_columns, A, B), start=1):

    if a != 0 or b != 0:

        if a != 0 and b != 0:
            status = "Aktif pada Produk A dan Produk B"

        elif a != 0:
            status = "Aktif pada Produk A"

        else:
            status = "Aktif pada Produk B"

        feature_aktif.append([
            no,
            feature,
            round(float(a), 6),
            round(float(b), 6),
            round(float(a**2), 6),
            round(float(b**2), 6),
            round(float(a*b), 6),
            status
        ])

feature_aktif_manual_df = pd.DataFrame(
    feature_aktif,
    columns=[
        "No",
        "Feature",
        "Ai",
        "Bi",
        "Ai²",
        "Bi²",
        "Ai×Bi",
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
berkontribusi = 0
hanyaA = 0
hanyaB = 0
tidakAktif = 0

for a, b in zip(A, B):

    if a != 0:
        aktifA += 1

    if b != 0:
        aktifB += 1

    if a != 0 and b != 0:
        berkontribusi += 1

    elif a != 0 and b == 0:
        hanyaA += 1

    elif a == 0 and b != 0:
        hanyaB += 1

    else:
        tidakAktif += 1    
# ==========================================================
# MEMBUAT RINGKASAN
# ==========================================================

# ==========================================================
# RINGKASAN HASIL PENGUJIAN
# ==========================================================

if cosine >= 0.80:
    kategori = "Sangat Mirip"

elif cosine >= 0.60:
    kategori = "Mirip"

elif cosine >= 0.40:
    kategori = "Cukup Mirip"

else:
    kategori = "Kurang Mirip"


ringkasan = [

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


    ["B. ANALISIS FEATURE", ""],

    ["Jumlah Feature",
     len(A)],

    ["Feature Aktif Produk A",
     aktifA],

    ["Feature Aktif Produk B",
     aktifB],

    ["Feature Berkontribusi",
     berkontribusi],

    ["Feature Hanya Produk A",
     hanyaA],

    ["Feature Hanya Produk B",
     hanyaB],

    ["Feature Tidak Aktif",
     tidakAktif],


    ["", ""],


    ["C. HASIL PERHITUNGAN COSINE", ""],

    ["Dot Product",
     round(dot,6)],

    ["Norma Produk A",
     round(normA,6)],

    ["Norma Produk B",
     round(normB,6)],

    ["Cosine Similarity",
     round(cosine,6)],

    ["Kategori Kemiripan",
     kategori]

]

ringkasan_df = pd.DataFrame(
    ringkasan,
    columns=["Keterangan", "Nilai"]
)
# ==========================================================
# PERHITUNGAN MATEMATIKA COSINE
# ==========================================================

matematika = [

    ["Σ(Ai × Bi)", round(jumlah_dot,6)],

    ["Σ(Ai²)", round(jumlah_A2,6)],

    ["Σ(Bi²)", round(jumlah_B2,6)],

    ["√Σ(Ai²)", round(math.sqrt(jumlah_A2),6)],

    ["√Σ(Bi²)", round(math.sqrt(jumlah_B2),6)],

    ["Penyebut", round(math.sqrt(jumlah_A2) * math.sqrt(jumlah_B2),6)],

    ["Cosine Similarity", round(cosine,6)]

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
    detail_df["A_x_B"] != 0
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

    "Feature Berkontribusi":[
        tfidf_stat["Feature Berkontribusi"],
        brand_stat["Feature Berkontribusi"],
        flavor_stat["Feature Berkontribusi"],
        volume_stat["Feature Berkontribusi"],
        price_stat["Feature Berkontribusi"]
    ],

    "Dot Product":[
        tfidf_stat["Dot Product"],
        brand_stat["Dot Product"],
        flavor_stat["Dot Product"],
        volume_stat["Dot Product"],
        price_stat["Dot Product"]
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
    worksheet = writer.sheets["Perhitungan_Manual"]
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

                    if nilai.startswith(("A.", "B.", "C.")):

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
from openpyxl.styles import Font
from openpyxl.styles import PatternFill

ws = workbook["Perhitungan_Manual"]

mulai = ws.max_row - 7

for row in range(mulai, ws.max_row + 1):

    for cell in ws[row]:

        cell.font = Font(bold=True)

        cell.fill = PatternFill(
            fill_type="solid",
            fgColor="FFF2CC"
        )      
# ==========================================================
# INFORMASI FEATURE VECTOR
# ==========================================================

print()
print("="*70)
print("INFORMASI FEATURE VECTOR")
print("="*70)

print("Jumlah Feature :", len(A))

print("Jumlah Feature Aktif Produk A :", np.count_nonzero(A))
print("Jumlah Feature Aktif Produk B :", np.count_nonzero(B))

print("="*70)
print("STATISTIK FEATURE")
print("="*70)

print(f"Jumlah Feature              : {len(A)}")
print(f"Feature Aktif Produk A      : {aktifA}")
print(f"Feature Aktif Produk B      : {aktifB}")
print(f"Feature Berkontribusi       : {berkontribusi}")
print(f"Feature Hanya Produk A      : {hanyaA}")
print(f"Feature Hanya Produk B      : {hanyaB}")
print(f"Feature Tidak Aktif         : {tidakAktif}")

print()
print("="*70)
print("KONTRIBUSI PER ATRIBUT")
print(f"Dot Product          : {tfidf_stat['Dot Product']:.6f}")
print(f"Kontribusi           : {tfidf_pct:.2f}%")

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

    print(f"Jumlah Feature         : {stat['Jumlah Feature']}")

    print(f"Feature Aktif A        : {stat['Feature Aktif A']}")

    print(f"Feature Aktif B        : {stat['Feature Aktif B']}")

    print(f"Feature Berkontribusi  : {stat['Feature Berkontribusi']}")

    print(f"Dot Product            : {stat['Dot Product']:.6f}")

    print(f"Kontribusi             : {persen:.2f}%")

# ==========================================================
# HASIL VERIFIKASI
# ==========================================================

print()
print("="*70)
print("HASIL VERIFIKASI COSINE SIMILARITY")
print("="*70)


print("Produk A")
print(hasil.iloc[pilihA]["product_name"])

print()

print("Produk B")
print(hasil.iloc[pilihB]["product_name"])

print()

print(f"Dot Product          : {dot:.6f}")

print(f"Norma Produk A       : {normA:.6f}")

print(f"Norma Produk B       : {normB:.6f}")

print(f"Cosine Similarity    : {cosine:.6f}")
print()

print("="*70)
print("PERHITUNGAN DOT PRODUCT")
print("="*70)

print(f"Σ(Ai × Bi) = {jumlah_dot:.6f}")

print()

print("="*70)
print("PERHITUNGAN NORMA PRODUK A")
print("="*70)

print(f"Σ(Ai²) = {jumlah_A2:.6f}")

print(f"||A|| = √{jumlah_A2:.6f}")

print(f"||A|| = {normA:.6f}")

print()

print("="*70)
print("PERHITUNGAN NORMA PRODUK B")
print("="*70)

print(f"Σ(Bi²) = {jumlah_B2:.6f}")

print(f"||B|| = √{jumlah_B2:.6f}")

print(f"||B|| = {normB:.6f}")

print()

print("="*70)
print("SUBSTITUSI RUMUS COSINE SIMILARITY")
print("="*70)

print()

print("                Σ(Ai × Bi)")
print("Cosine = ------------------------------")
print("          √Σ(Ai²) × √Σ(Bi²)")

print()

print(f"        {jumlah_dot:.6f}")
print("Cosine = ------------------------------")
print(f"        {normA:.6f} × {normB:.6f}")

print()

print(f"Cosine = {jumlah_dot:.6f} / {(normA*normB):.6f}")

print()

print(f"Cosine = {cosine:.6f}")
print("="*70)
print("FILE BERHASIL DISIMPAN")
print("="*70)
print(OUTPUT_FILE)