import streamlit as st
import pickle
import pandas as pd
import requests
import os

def download_file_from_google_drive(id, destination):
    """
    Downloads a large file from Google Drive, handling the virus scan warning.
    """
    URL = "https://docs.google.com/uc?export=download"

    with st.spinner(f'Downloading {destination}... This is a large file and may take a few moments.'):
        session = requests.Session()

        response = session.get(URL, params={'id': id}, stream=True)
        token = get_confirm_token(response)

        if token:
            params = {'id': id, 'confirm': token}
            response = session.get(URL, params=params, stream=True)

        save_response_content(response, destination)

def get_confirm_token(response):
    for key, value in response.cookies.items():
        if key.startswith('download_warning'):
            return value
    return None

def save_response_content(response, destination):
    CHUNK_SIZE = 32768
    total_size = int(response.headers.get('content-length', 0))
    progress_bar = st.progress(0)
    
    with open(destination, "wb") as f:
        bytes_downloaded = 0
        for chunk in response.iter_content(CHUNK_SIZE):
            if chunk: # filter out keep-alive new chunks
                f.write(chunk)
                bytes_downloaded += len(chunk)
                progress_bar.progress(min(1.0, bytes_downloaded / total_size if total_size > 0 else 0))
    progress_bar.progress(1.0)


def fetch_poster_omdb(imdb_id):
    # This function remains the same
    imdb_id_str = str(imdb_id).zfill(7)
    api_key = "669ee777" # Make sure your key is here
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
    # This function remains the same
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

# --- File IDs and Paths ---
# You only need the File ID from your shareable link
SIMILARITY_FILE_ID = "1w_9ia2zYcK4pG9I08ItwHlJaovlHYT7b"
# <-- PASTE YOUR FILE ID HERE
SIMILARITY_FILE_PATH = "similarity .pkl"
MOVIES_FILE_PATH = "movies_with_ids.pkl"

# --- Download the large file if it doesn't exist ---
if not os.path.exists(SIMILARITY_FILE_PATH):
    download_file_from_google_drive(SIMILARITY_FILE_ID, SIMILARITY_FILE_PATH)

# --- Load Data ---
# These must be loaded AFTER the download check
movies_dict = pickle.load(open(MOVIES_FILE_PATH, 'rb'))
movies = pd.DataFrame(movies_dict)
# CHANGE THE LINE BACK TO THIS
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






