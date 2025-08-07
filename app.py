from flask import Flask, render_template, request
from fuzzy_rekomendasi_film_3 import rekomendasikan_film

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    hasil = []
    if request.method == 'POST':
        rating = float(request.form['rating'])
        popularity = float(request.form['popularity'])
        hasil = rekomendasikan_film(rating, popularity)
    return render_template('index.html', hasil=hasil)

if __name__ == '__main__':
    app.run(debug=True)
