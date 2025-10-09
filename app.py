import streamlit as st
import pickle
import pandas as pd
import requests
import os

def download_file(url, filename):
    """Downloads a file from a URL and shows a progress bar."""
    with st.spinner(f'Downloading {filename}... This may take a moment.'):
        response = requests.get(url, stream=True)
        total_size = int(response.headers.get('content-length', 0))
        block_size = 1024  # 1 Kibibyte
        progress_bar = st.progress(0)
        
        with open(filename, 'wb') as file:
            for data in response.iter_content(block_size):
                progress_bar.progress(min(1.0, file.tell() / total_size if total_size > 0 else 0))
                file.write(data)
        progress_bar.progress(1.0)

def fetch_poster_omdb(imdb_id):
    # This function remains the same as before
    imdb_id_str = str(imdb_id).zfill(7)
    api_key = "669ee777"
    url = f"http://www.omdbapi.com/?i=tt{imdb_id_str}&apikey={api_key}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        if data.get('Response') == 'True' and 'Poster' in data and data['Poster'] != 'N/A':
            return data['Poster']
    except requests.exceptions.RequestException:
        pass
    return "https://via.placeholder.com/500x750.png?text=Poster+Not+Available"


def recommend(movie):
    # This function remains the same as before
    try:
        movie_index = movies[movies['title'] == movie].index[0]
    except IndexError:
        st.error("Movie not found. Please select another.")
        return [], []
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]
    recommended_movies, recommended_movies_posters = [], []
    for i in movies_list:
        movie_details = movies.iloc[i[0]]
        recommended_movies.append(movie_details.title)
        recommended_movies_posters.append(fetch_poster_omdb(movie_details.imdbId))
    return recommended_movies, recommended_movies_posters

# --- File URLs and Paths ---
SIMILARITY_FILE_URL = "https://drive.google.com/uc?export=download&id=14jV6ijNbcq3GoVtYh9eXvinqiAlNbLYK" # <-- PASTE YOUR LINK ID HERE
SIMILARITY_FILE_PATH = "similarity.pkl"
MOVIES_FILE_PATH = "movies_with_ids.pkl" # This file is small, keep it in GitHub

# --- Download the large file if it doesn't exist ---
if not os.path.exists(SIMILARITY_FILE_PATH):
    download_file(SIMILARITY_FILE_URL, SIMILARITY_FILE_PATH)

# --- Load Data ---
movies_dict = pickle.load(open(MOVIES_FILE_PATH, 'rb'))
movies = pd.DataFrame(movies_dict)
# ... your code to download the file ...
if not os.path.exists(SIMILARITY_FILE_PATH):
    download_file(SIMILARITY_FILE_URL, SIMILARITY_FILE_PATH)

# --- ADD THIS TEMPORARY DEBUGGING BLOCK ---
st.warning("--- DEBUGGING INFO ---")
try:
    file_size = os.path.getsize(SIMILARITY_FILE_PATH)
    st.text(f"File Size: {file_size / 1024 / 1024:.2f} MB")
    
    with open(SIMILARITY_FILE_PATH, 'rb') as f:
        first_200_bytes = f.read(200)
    
    st.text("First 200 bytes of the downloaded file:")
    st.code(first_200_bytes)
except Exception as e:
    st.error(f"Error reading the file for debug: {e}")
st.warning("--- END DEBUGGING ---")
# --- REMOVE THIS BLOCK AFTER YOU SOLVE THE ERROR ---


# This is the original line that is failing
similarity = pickle.load(open(SIMILARITY_FILE_PATH, 'rb'))
similarity = pickle.load(open(SIMILARITY_FILE_PATH, 'rb'))

# --- Streamlit UI ---
st.title('Movie Recommender System')
selected_movie_name = st.selectbox(
    'Select a movie you like, and we will recommend similar ones:',
    movies['title'].values
)
if st.button('Recommend'):
    with st.spinner('Finding recommendations...'):
        names, posters = recommend(selected_movie_name)
        if names:
            cols = st.columns(5)
            for i in range(5):
                with cols[i]:
                    st.text(names[i])

                    st.image(posters[i])


