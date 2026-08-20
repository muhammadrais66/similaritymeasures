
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
FEATURE_FILE = r"C:\skripsi rais\perhitungan similarity\output\17_Jaccard_Feature_Matrix.xlsx"
OUTPUT_FILE = r"C:\skripsi rais\perhitungan similarity\hasil\18A_Verifikasi_Jaccard.xlsx"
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
print("="*70)
print("KOLOM INFO PRODUK")
print("="*70)
print(info_df.columns.tolist())
print("="*70)
feature_df = pd.read_excel(FEATURE_FILE)
feature_df.columns = feature_df.columns.map(str)
# ==========================================================
# MEMBENTUK FEATURE MATRIX
# ==========================================================

identity_columns = [
    "product_name",    
]

feature_columns = [
    col for col in feature_df.columns
    if col not in identity_columns
]

# ==========================================================
# MENGELOMPOKKAN FEATURE BERDASARKAN ATRIBUT
# ==========================================================

tfidf_cols = []
brand_cols = []
flavor_cols = []
volume_cols = []
price_cols = []

for col in feature_columns:

    col = str(col)

    if col.startswith("Brand_"):

        brand_cols.append(col)

    elif col.startswith("Flavor_"):

        flavor_cols.append(col)

    elif col.startswith("Volume_"):

        volume_cols.append(col)

    elif col.startswith("Price_"):

        price_cols.append(col)

    else:

        tfidf_cols.append(col)

print()
print("="*70)
print("STATISTIK FEATURE")
print("="*70)

print(f"TF-IDF Feature : {len(tfidf_cols)}")
print(f"Brand Feature  : {len(brand_cols)}")
print(f"Flavor Feature : {len(flavor_cols)}")
print(f"Volume Feature : {len(volume_cols)}")
print(f"Price Feature  : {len(price_cols)}")
print(f"Total Feature  : {len(feature_columns)}")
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

rowA = info_df.iloc[indexA]
rowB = info_df.iloc[indexB]

A = (
    feature_df.iloc[indexA][feature_columns]
    .astype(float)
    .to_numpy()
)

B = (
    feature_df.iloc[indexB][feature_columns]
    .astype(float)
    .to_numpy()
)

# Ambil baris langsung dari Feature Matrix

print(f"Nama      : {rowA['product_name']}")
print(f"Brand     : {rowA['brand']}")
print(f"Flavor    : {rowA['flavor']}")
print(f"Volume    : {rowA['volume']} ml")
print(f"Harga     : Rp{int(rowA['price']):,}")

print()

print("="*70)
print("IDENTITAS PRODUK B")
print("="*70)

print(f"Nama      : {rowB['product_name']}")
print(f"Brand     : {rowB['brand']}")
print(f"Flavor    : {rowB['flavor']}")
print(f"Volume    : {rowB['volume']} ml")
print(f"Harga     : Rp{int(rowB['price']):,}")

# Ambil feature vector
A = (
    feature_df.iloc[indexA][feature_columns]
    .astype(float)
    .to_numpy()
)

B = (
    feature_df.iloc[indexB][feature_columns]
    .astype(float)
    .to_numpy()
)


A_binary = A > 0
B_binary = B > 0

# ==========================================================
# PERHITUNGAN JACCARD SIMILARITY
# ==========================================================

intersection = np.sum(
    A_binary & B_binary
)


union = np.sum(
    A_binary | B_binary
)


if union == 0:

    jaccard = 0

else:

    jaccard = intersection / union
# Persentase kemiripan
persentase_kemiripan = jaccard * 100
# ==========================================================
# ANALISIS FEATURE JACCARD
# ==========================================================

feature_A = set(
    np.where(A_binary)[0]
)

feature_B = set(
    np.where(B_binary)[0]
)

feature_sama = feature_A.intersection(
    feature_B
)

feature_gabungan = feature_A.union(
    feature_B
)

jumlah_A = len(feature_A)

jumlah_B = len(feature_B)

jumlah_sama = len(feature_sama)

jumlah_gabungan = len(feature_gabungan)
# ==========================================================
# DETAIL FEATURE YANG SAMA
# ==========================================================

feature_sama_nama = [

    feature_columns[i]

    for i in feature_sama

]
# ==========================================================
# DETAIL FEATURE JACCARD
# ==========================================================
# ==========================================================
# DETAIL FEATURE JACCARD
# ==========================================================
detail = []
for no, feature in enumerate(feature_columns, start=1):

    index_feature = no - 1

    aktif_A = 1 if index_feature in feature_A else 0

    aktif_B = 1 if index_feature in feature_B else 0


    if aktif_A == 1 and aktif_B == 1:

        status = "Sama"

    elif aktif_A == 1:

        status = "Produk A"

    elif aktif_B == 1:

        status = "Produk B"

    else:

        status = "Tidak Aktif"

    detail.append([

        no,

        feature,

        aktif_A,

        aktif_B,

        status

    ])
# ==========================================================
# PERHITUNGAN MANUAL JACCARD
# ==========================================================

manual = []

for no, feature in enumerate(feature_columns, start=1):

    idx = no - 1

    ai = 1 if idx in feature_A else 0
    bi = 1 if idx in feature_B else 0

    irisan = 1 if (ai == 1 and bi == 1) else 0
    gabungan = 1 if (ai == 1 or bi == 1) else 0

    if irisan == 1:
        status = "Intersection"

    elif gabungan == 1:
        status = "Union"

    else:
        status = "Tidak Aktif"

    manual.append([
        no,
        feature,
        ai,
        bi,
        irisan,
        gabungan,
        status
    ])
# ==========================================================
# RINGKASAN PERHITUNGAN
# ==========================================================

manual.append(["", "", "", "", "", "", ""])
manual.append(["", "RINGKASAN PERHITUNGAN", "", "", "", "", ""])

manual.append([
    "",
    "|A| (Feature Produk A)",
    "",
    "",
    "",
    "",
    jumlah_A
])

manual.append([
    "",
    "|B| (Feature Produk B)",
    "",
    "",
    "",
    "",
    jumlah_B
])

manual.append([
    "",
    "|A ∩ B| (Intersection)",
    "",
    "",
    "",
    "",
    jumlah_sama
])

manual.append([
    "",
    "|A ∪ B| (Union)",
    "",
    "",
    "",
    "",
    jumlah_gabungan
])

manual.append([
    "",
    "Jaccard Similarity",
    "",
    "",
    "",
    "",
    jaccard
])

manual.append([
    "",
    "Persentase Kemiripan",
    "",
    "",
    "",
    "",
    persentase_kemiripan
])


manual_df = pd.DataFrame(
    manual,
    columns=[
        "No",
        "Feature",
        "Ai",
        "Bi",
        "Ai∩Bi",
        "Ai∪Bi",
        "Status"
    ]
)
# BUAT DATAFRAME DETAIL
detail_df = pd.DataFrame(

    detail,

    columns=[

        "No",

        "Feature",

        "Produk_A",

        "Produk_B",

        "Status"

    ]

)
feature_aktif_df = detail_df[

    detail_df["Status"] != "Tidak Aktif"

].copy()
feature_sama_df = detail_df[

    detail_df["Status"] == "Sama"

].copy()
# NAMA FEATURE YANG SAMA

feature_sama_nama = feature_sama_df["Feature"].tolist()

# ==========================================================
# KATEGORI JACCARD
# ==========================================================

if jaccard >= 0.75:

    kategori = "Sangat Mirip"

elif jaccard >= 0.50:

    kategori = "Mirip"

elif jaccard >= 0.25:

    kategori = "Cukup Mirip"

else:

    kategori = "Kurang Mirip"
# ==========================================================
# MEMBUAT RINGKASAN
# ==========================================================

# ==========================================================
# RINGKASAN HASIL PENGUJIAN JACCARD
# ==========================================================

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
    f"Rp{int(rowA['price']):,}"],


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
    f"Rp{int(rowB['price']):,}"],


    ["", ""],


    ["C. ANALISIS FEATURE JACCARD", ""],


    ["Jumlah Feature",
     len(feature_columns)],


    ["Feature Aktif Produk A",
     jumlah_A],


    ["Feature Aktif Produk B",
     jumlah_B],


    ["Feature Sama (Intersection)",
     jumlah_sama],

    ["Detail Feature Sama",
    ", ".join(feature_sama_nama)],

    ["Feature Gabungan (Union)",
     jumlah_gabungan],


    ["", ""],


    ["D. HASIL PERHITUNGAN JACCARD", ""],

    ["Intersection",
    jumlah_sama],

    ["Union",
    jumlah_gabungan],

    ["Jaccard Similarity",
    round(jaccard,6)],

    ["Persentase Kemiripan",
    f"{persentase_kemiripan:.2f}%"],

    ["Kategori Kemiripan",
    kategori]

]
ringkasan_df = pd.DataFrame(
    ringkasan,
    columns=[
        "Keterangan",
        "Nilai"
    ]
)

# ==========================================================
# PERHITUNGAN MATEMATIKA JACCARD
# ==========================================================


matematika = [

    ["|A|", jumlah_A],

    ["|B|", jumlah_B],

    ["|A ∩ B|", jumlah_sama],

    ["|A ∪ B|", jumlah_gabungan],

    ["Jaccard Similarity", round(jaccard,6)],

    ["Persentase Kemiripan", round(persentase_kemiripan,2)]

]

matematika_df = pd.DataFrame(
    matematika,
    columns=[
        "Komponen",
        "Nilai"
    ]
)
# ==========================================================
# KONTRIBUSI ATRIBUT
# ==========================================================

# ==========================================================
# MENYIMPAN HASIL KE EXCEL
# ==========================================================

with pd.ExcelWriter(
    OUTPUT_FILE,
    engine="openpyxl"
) as writer:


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


    feature_sama_df.to_excel(
        writer,
        sheet_name="Feature_Sama",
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
    ws = writer.sheets["Perhitungan_Manual"]

    mulai = ws.max_row - 7

    for row in range(mulai, ws.max_row + 1):

        for cell in ws[row]:

            cell.font = Font(
                bold=True
            )

            cell.fill = PatternFill(
                fill_type="solid",
                fgColor="FFF2CC"
            )
    feature_sama_detail_df = pd.DataFrame(

        feature_sama_nama,

        columns=[
            "Feature Sama"
        ]

    )


    feature_sama_detail_df.to_excel(
        writer,
        sheet_name="Detail_Feature_Sama",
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

        # Format header
        for cell in ws[1]:

            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = center
        # Format section judul pada Ringkasan
        if sheet == "Ringkasan":

            ws = workbook[sheet]

            for row in ws.iter_rows():

                nilai = row[0].value

                if isinstance(nilai,str):

                    if nilai.startswith(("A.","B.","C.","D.")):

                        for cell in row:

                            cell.font = Font(
                                bold=True,
                                color="FFFFFF"
                            )

                            cell.fill = PatternFill(
                                fill_type="solid",
                                fgColor="1F4E78"
                            )

        # Auto lebar kolom
        for column in ws.columns:

            panjang = 0

            kolom = get_column_letter(column[0].column)

            for cell in column:

                try:
                    if len(str(cell.value)) > panjang:
                        panjang = len(str(cell.value))
                except:
                    pass

            ws.column_dimensions[kolom].width = min(panjang + 3, 50)


# ==========================================================
# INFORMASI FEATURE JACCARD
# ==========================================================

print()

print("="*70)

print("INFORMASI FEATURE JACCARD")

print("="*70)


print("Jumlah Feature :", len(feature_columns))

print(
    "Feature Aktif Produk A :",
    jumlah_A
)

print(
    "Feature Aktif Produk B :",
    jumlah_B
)

print(
    "Feature Sama           :",
    jumlah_sama
)
print(
    "Detail Feature Sama    :",
    feature_sama_nama
)
print(
    "Feature Gabungan       :",
    jumlah_gabungan
)

print("="*70)
print("STATISTIK JACCARD")
print("="*70)


print(
    f"Jumlah Feature           : {len(feature_columns)}"
)

print(
    f"Feature Produk A         : {jumlah_A}"
)

print(
    f"Feature Produk B         : {jumlah_B}"
)

print(
    f"Feature Sama             : {jumlah_sama}"
)

print(
    f"Feature Gabungan         : {jumlah_gabungan}"
)


# ==========================================================
# HASIL VERIFIKASI
# ==========================================================

print()
print("="*70)
print("HASIL VERIFIKASI JACCARD SIMILARITY")
print("="*70)


print("Produk A")
print(hasil.iloc[pilihA]["product_name"])

print()

print("Produk B")
print(hasil.iloc[pilihB]["product_name"])

print()

print(
    f"Intersection         : {jumlah_sama}"
)

print(
    f"Union                : {jumlah_gabungan}"
)

print(
    f"Jaccard Similarity   : {jaccard:.6f}"
)
print(
    f"Persentase Kemiripan : {persentase_kemiripan:.2f}%"
)
print(
    f"Kategori             : {kategori}"
)
print("="*70)
print("PERHITUNGAN MANUAL JACCARD")
print("="*70)

print()

print(f"Jumlah Feature Produk A      = {jumlah_A}")

print(f"Jumlah Feature Produk B      = {jumlah_B}")

print()

print(f"Intersection |A ∩ B|         = {jumlah_sama}")

print(f"Union |A ∪ B|                = {jumlah_gabungan}")

print()

print("Jaccard Similarity")

print()

print("        |A ∩ B|")

print("-----------------------")

print("        |A ∪ B|")

print()

print(f"        {jumlah_sama}")

print("-----------------------")

print(f"        {jumlah_gabungan}")

print()

print(f"Jaccard Similarity = {jumlah_sama} / {jumlah_gabungan}")

print()

print(f"Jaccard Similarity = {jaccard:.6f}")

print()

print(f"Persentase Kemiripan = {persentase_kemiripan:.2f}%")
print("="*70)
print("FILE BERHASIL DISIMPAN")
print("="*70)
print(OUTPUT_FILE)