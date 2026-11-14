import requests
import json
import os
import dotenv 

class Movies:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.themoviedb.org/3"

    def search_movies(self, query ,page=1):
        url = f"{self.base_url}/search/movie"
        params = {
            "api_key": self.api_key,
            "query": query,
            "page": page
        }
        response = requests.get(url, params=params)
        self.print_movie(response.json() ,page=page)

    def get_movie_details(self, movie_id):
        url = f"{self.base_url}/movie/{movie_id}"
        params = {
            "api_key": self.api_key ,
            "page": 1
        }
        response = requests.get(url, params=params)
        self.print_one_movie(response.json())

    def get_popular_movies(self , page=1):
        url = f"{self.base_url}/movie/popular"
        params = {
            "api_key": self.api_key,
            "page": page
        }
        response = requests.get(url, params=params)
        self.print_movie(response.json() ,  page=page)


    def get_top_rated_movies(self ,page=1):
        url = f"{self.base_url}/movie/top_rated"
        params = {
            "api_key": self.api_key,
            "page": page
        }
        response = requests.get(url, params=params)
        self.print_movie(response.json() , page=page)

    def get_upcoming_movies(self ,page=1):
        url = f"{self.base_url}/movie/upcoming"
        params = {
            "api_key": self.api_key,
            "page": page
        }
        response = requests.get(url, params=params)
        self.print_movie(response.json() , page=page)

    def get_now_playing_movies(self ,page=1):
        url = f"{self.base_url}/movie/now_playing"
        params = {
            "api_key": self.api_key,
            "page": page
        }
        response = requests.get(url, params=params)
        self.print_movie(response.json() , page=page)

    def print_movie(self, data ,page=1):
        for movie in data.get('results', []):
            print()
            print(f"ID: {movie.get('id')}")
            print(f"Title: {movie.get('title')}")
            print(f"Release Date: {movie.get('release_date')}")
            print(f"Overview: {movie.get('overview')}")
            print(f"Vote Average: {movie.get('vote_average')}")
            print(f"Vote Count: {movie.get('vote_count')}")
            print("-" * 40)
        print(f"Page: {movie.get('page', page)} of {movie.get('total_pages')}")

    def print_one_movie(self, movie):  
        print()
        print(f"ID: {movie.get('id')}")
        print(f"Title: {movie.get('title')}")
        print(f"Release Date: {movie.get('release_date')}")
        print(f"Overview: {movie.get('overview')}")
        print(f"Vote Average: {movie.get('vote_average')}")
        print(f"Vote Count: {movie.get('vote_count')}")
        print("-" * 40)
           
    



def main():
    dotenv.load_dotenv()
    api_key = os.getenv("TMDB_API_KEY")
    if not api_key:
        raise ValueError("TMDB_API_KEY not found in environment variables.")

    movies = Movies(api_key)

    while True:
        print("\nMovie Database Menu:")
        print("1. Search for a movie")
        print("2. Get movie details by ID")
        print("3. Get popular movies")
        print("4. Get top-rated movies")
        print("5. Get upcoming movies")
        print("6. Get now playing movies")
        print("7. Exit")

        choice = input("Enter your choice (1-7): ")

        if choice == "1":
            query = input("Enter movie name to search: ")
            page = get_page_number()
            movies.search_movies(query , page=page)
        elif choice == "2":
            movie_id = input("Enter movie ID: ")
            movies.get_movie_details(movie_id)
        
        elif choice == "3":
            page = get_page_number()
            movies.get_popular_movies(page=page)
             
        elif choice == "4":
            page = get_page_number()
            movies.get_top_rated_movies(page=page)
            
        elif choice == "5":
            page = get_page_number()
            movies.get_upcoming_movies(page=page)
        elif choice == "6":
            page = get_page_number()
            movies.get_now_playing_movies(page=page)
        elif choice == "7":
            print("Exiting the program.")
            break
        else:
            print("Invalid choice. Please try again.")


def get_page_number():
    page = input("Enter page number (default is 1): ")          
    if not page:
        page = 1
    else:
        page = int(page)
       
    return page

if __name__ == "__main__":
    main()