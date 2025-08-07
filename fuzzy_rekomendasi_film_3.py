import pandas as pd
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt

# Baca dataset dari file Excel
df = pd.read_excel("movies.xlsx")

# Memisahkan genre menjadi list lowercase
df['Genre_List'] = df['GENRE'].astype(str).apply(lambda x: [g.strip().lower() for g in x.split(',')])

# Ambil semua genre unik
unique_genres = set(genre for genres in df['Genre_List'] for genre in genres)

# Tampilkan genre yang tersedia
print("Genre yang tersedia di dataset:")
print("\n".join(sorted(unique_genres)))

# Input genre dari user
input_genre = input("\nMasukkan genre film: ").strip().lower()

# Filter berdasarkan genre
filtered_df = df[df['Genre_List'].apply(lambda genres: input_genre in genres)]

if filtered_df.empty:
    print(f"Tidak ada film dengan genre '{input_genre}' yang ditemukan.")
else:
    # Definisikan variabel fuzzy
    rating = ctrl.Antecedent(np.arange(0, 11, 0.1), 'rating')
    score = ctrl.Consequent(np.arange(0, 101, 1), 'score')

    # Fungsi keanggotaan rating
    rating['low'] = fuzz.trapmf(rating.universe, [0, 0, 4, 6])
    rating['medium'] = fuzz.trimf(rating.universe, [4, 6, 8])
    rating['high'] = fuzz.trapmf(rating.universe, [6, 8, 10, 10])

    # Fungsi keanggotaan score
    score['low'] = fuzz.trapmf(score.universe, [0, 0, 25, 50])
    score['medium'] = fuzz.trimf(score.universe, [25, 50, 75])
    score['high'] = fuzz.trapmf(score.universe, [50, 75, 100, 100])

    # Visualisasi fungsi keanggotaan
    rating.view()
    plt.title("Fungsi Keanggotaan Rating")
    plt.show()

    score.view()
    plt.title("Fungsi Keanggotaan Score")
    plt.show()

    # Aturan fuzzy
    rule1 = ctrl.Rule(rating['low'], score['low'])
    rule2 = ctrl.Rule(rating['medium'], score['medium'])
    rule3 = ctrl.Rule(rating['high'], score['high'])

    scoring_ctrl = ctrl.ControlSystem([rule1, rule2, rule3])
    scoring = ctrl.ControlSystemSimulation(scoring_ctrl)

    # Hitung skor fuzzy
    scores = []
    for _, row in filtered_df.iterrows():
        scoring.input['rating'] = row['RATING']
        scoring.compute()
        scores.append(scoring.output['score'])

    filtered_df = filtered_df.copy()
    filtered_df['Score'] = scores

    # Urutkan dan ambil top 3
    sorted_df = filtered_df.sort_values(by='Score', ascending=False)
    sorted_df = sorted_df.drop_duplicates(subset=['MOVIES'], keep='first')
    top_3_df = sorted_df.head(3)

    print("\n3 Film yang direkomendasikan:")
    print(top_3_df[['MOVIES', 'GENRE', 'RATING', 'Score']])

    # Visualisasi defuzzifikasi dari salah satu film
    example_rating = top_3_df.iloc[0]['RATING']
    scoring.input['rating'] = example_rating
    scoring.compute()

    score.view(sim=scoring)
    plt.title(f"Proses Defuzzifikasi untuk Rating {example_rating:.1f}")
    plt.show()
