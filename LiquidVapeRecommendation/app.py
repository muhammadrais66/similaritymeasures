from flask import Flask, render_template
import pandas as pd 

app = Flask(__name__)

@app.route("/")
def dashboard():

    df = pd.read_excel("data/04_Informasi_Produk.xlsx")

    jumlah_produk = len(df)

    jumlah_brand = df["brand"].nunique()

    jumlah_flavor = df["flavor"].nunique()

    jumlah_volume = df["volume"].nunique()

    return render_template(
        "dashboard.html",
        produk=jumlah_produk,
        brand=jumlah_brand,
        flavor=jumlah_flavor,
        volume=jumlah_volume
    )

@app.route("/dataset")
def dataset():

    df = pd.read_excel("data/04_Informasi_Produk.xlsx")

    produk = df.to_dict(orient="records")

    return render_template(
        "dataset.html",
        produk=produk
    )

@app.route("/preprocessing")
def preprocessing():

    import pandas as pd
    import os
    from flask import request

    menu = {

        "Tokenisasi":"01_Tokenisasi.xlsx",
        "Statistik Token":"02_Statistik_Token.xlsx",
        "Vocabulary":"03_Vocabulary_Sementara.xlsx",
        "Informasi Produk":"04_Informasi_Produk.xlsx",
        "Document Frequency":"05_Document_Frequency.xlsx",
        "TF Matrix":"06_TF_Matrix.xlsx",
        "Top DF":"07_Top_DF.xlsx",
        "IDF":"08_IDF.xlsx",
        "TF-IDF Matrix":"09_TF_IDF_Matrix.xlsx",
        "Ranking IDF":"10_Ranking_IDF.xlsx",
        "One-Hot Encoding":"11_OneHot.xlsx",
        "Normalisasi":"13_Normalisasi.xlsx",
        "Feature Matrix":"15_Feature_Matrix.xlsx"

    }

    pilihan = request.args.get("file")

    data = None

    if pilihan in menu:

        path = os.path.join("data", menu[pilihan])

        if os.path.exists(path):

            df = pd.read_excel(path)

            data = df.head(100).to_html(
                classes="table table-striped table-bordered table-hover",
                index=False
            )

    return render_template(
        "preprocessing.html",
        menu=menu,
        data=data,
        pilihan=pilihan
    )

@app.route("/feature")
def feature():
    return render_template("feature.html")

@app.route("/similarity")
def similarity():
    return render_template("similarity.html")

@app.route("/recommendation")
def recommendation():
    return render_template("recommendation.html")

@app.route("/evaluation")
def evaluation():
    return render_template("evaluation.html")

@app.route("/comparison")
def comparison():
    return render_template("comparison.html")

@app.route("/about")
def about():
    return render_template("about.html")

if __name__ == "__main__":
    app.run(debug=True)