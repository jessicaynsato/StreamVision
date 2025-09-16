import json
import time

from repositories.temp_netflix_titles_repository import TempNetflixTitlesRepository

from controllers.gemini_controller import GeminiController


class TempNetflixTitlesController:
    """
    A class to represent a temporary storage for Netflix titles.
    """

    def __init__(self):
        pass


    def set_missing_directors(self):
        """
        Set missing directors for records in the temporary Netflix titles repository.
        This method retrieves records with null directors, queries the Gemini model for missing directors,
        and updates the records in the database.
        """

        # Get all records from the temporary Netflix titles repository
        temp_netflix_titles_repo = TempNetflixTitlesRepository()
        null_directors = temp_netflix_titles_repo.get_null_directors()

        # Iterate over the records
        for record in null_directors:
            # Print the record
            print("\n", record)

            # # Sleep for 1 second to avoid rate limiting
            # time.sleep(1)

            missing_directors = self.get_missing_directors(
                type=record["type"],
                title=record["title"],
                actor=record["actor"],
            )
            # Print the missing directors
            print(f"Missing directors: {missing_directors}")
            
            # Update the record in the database
            try:
                temp_netflix_titles_repo.update_director(
                    show_id=record["show_id"],
                    director=missing_directors["directors"],
                )
                print(f"Updated record with show_id {record['show_id']} successfully.")
            except Exception as e:
                print(f"Error updating record with show_id {record['show_id']}: {e}")
                raise e


    def get_missing_directors(self, type: str, title: str, actor: str) -> str:
        """
        Get missing directors for a given title and actor using the Gemini model.
        Args:
            type (str): The type of the title (e.g., "movie", "tv show").
            title (str): The title of the movie or series.
            actor (str): The actor of the movie or series.
        Returns:
            str: A list of directors.
        """

        # Craft the prompt for Gemini
        prompt = f"""

        Who is the director of this {type} named {title} and the actor is {actor}?

        Return the result in a structured JSON. If there is more than one director, use a coma to join them using this format:

            - directors: (the director's first, middle and last name, second director's first, middle and last name, ...)

        If you don't know the answer, return directors: unknown.
        """

        # Initialize the Gemini model
        director_generator = GeminiController()

        # Generate content using the Gemini model
        response = director_generator.model.generate_content(prompt)

        # Parse the JSON response
        response_json = json.loads(response.text)

        return response_json
    
    def set_missing_actor(self):
        """
        Set missing actor for records in the temporary Netflix titles repository.
        This method retrieves records with null actor, queries the Gemini model for missing actors,
        and updates the records in the database.
        """

        # Get all records from the temporary Netflix titles repository
        temp_netflix_titles_repo = TempNetflixTitlesRepository()
        null_actor = temp_netflix_titles_repo.get_null_actor()

        # Iterate over the records
        for record in null_actor:
            # Print the record
            print("\n", record)

            # Sleep for 1 second to avoid rate limiting
            # time.sleep(1)

            missing_actor = self.get_missing_actor(
                type=record["type"],
                title=record["title"],
                director=record["director"],
                year=record["release_year"],
            )
            # Print the missing actor
            print(f"Missing actor: {missing_actor}")
            
            # Update the record in the database
            try:
                temp_netflix_titles_repo.update_actor(
                    show_id=record["show_id"],
                    actor=missing_actor["cast"],
                )
                print(f"Updated record with show_id {record['show_id']} successfully.")
            except Exception as e:
                print(f"Error updating record with show_id {record['show_id']}: {e}")
                raise e

    def get_missing_actor(self, type: str, title: str, director: str, year:int) -> str:
        """
        Get missing actor for a given title and directors using the Gemini model.
        Args:
            type (str): The type of the title (e.g., "movie", "tv show").
            title (str): The title of the movie or series.
            directors (str): The directors of the movie or series.
            year (int): The release year of the movie or series.
        Returns:
            str: A list of directors.
        """

        # Craft the prompt for Gemini
        prompt = f"""

        Who are the cast of this {type} named {title} and the directors are {director} from {year}?

        Return the result in a structured JSON. If there is more than one actor in the cast, use a coma to join them using this format:

            - cast: (the actor's first, middle and last name, second actor's first, middle and last name, ...)

        If you don't know the answer, return cast: unknown.
        """

        # Initialize the Gemini model
        actor_generator = GeminiController()

        # Generate content using the Gemini model
        response = actor_generator.model.generate_content(prompt)

        # Parse the JSON response
        response_json = json.loads(response.text)

        return response_json


    def set_missing_country(self):
        """
        Set missing country for records in the temporary Netflix titles repository.
        This method retrieves records with null country, queries the Gemini model for missing country,
        and updates the records in the database.
        """

        # Get all records from the temporary Netflix titles repository
        temp_netflix_titles_repo = TempNetflixTitlesRepository()
        null_country = temp_netflix_titles_repo.get_null_country()

        # Iterate over the records
        for record in null_country:
            # Print the record
            print("\n", record)

            # Sleep for 1 second to avoid rate limiting
            # time.sleep(1)

            missing_country = self.get_missing_country(
                type=record["type"],
                title=record["title"],
                director=record["director"],
                year=record["release_year"],
            )
            # Print the missing country
            print(f"Missing country: {missing_country}")
            
            # Update the record in the database
            try:
                temp_netflix_titles_repo.update_country(
                    show_id=record["show_id"],
                    country=missing_country["country"],
                )
                print(f"Updated record with show_id {record['show_id']} successfully.")
            except Exception as e:
                print(f"Error updating record with show_id {record['show_id']}: {e}")
                raise e

    def get_missing_country(self, type: str, title: str, director: str, year:int) -> str:
        """
        Get missing country for a given title and directors using the Gemini model.
        Args:
            type (str): The type of the title (e.g., "movie", "tv show").
            title (str): The title of the movie or series.
            directors (str): The directors of the movie or series.
            year (int): The release year of the movie or series.
        Returns:
            str: A list of directors.
        """

        # Craft the prompt for Gemini
        prompt = f"""

        Which country is this {type} named {title} directed by {director} in {year} from?

        Return the result in a structured JSON. If there is more than one country, use a coma to join them using this format:

            - country: (first country name, second country name, ...)

        Don't use abbreviations, use the full country name.
        If you don't know the answer, return country: unknown.
        """

        # Initialize the Gemini model
        country_generator = GeminiController()

        # Generate content using the Gemini model
        response = country_generator.model.generate_content(prompt)

        # Parse the JSON response
        response_json = json.loads(response.text)

        return response_json

