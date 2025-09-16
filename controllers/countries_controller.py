import json
import pandas as pd
from sqlalchemy import create_engine

from config import DB_CONFIG

from repositories.temp_netflix_titles_repository import TempNetflixTitlesRepository
from repositories.temp_countries_repository import TempCountriesRepository
from repositories.countries_repository import CountriesRepository



class CountriesController:

    def __init__(self):
        pass

    def _get_country_standardization_map(self):
        """
        Private method to define the country name standardization map.
        """
        return {
            "usa": "United States",
            "u.s.a.": "United States",
            "united states of america": "United States",
            "uk": "United Kingdom",
            "u.k.": "United Kingdom",
            "bosnia and herzegovina": "Bosnia and Herzegovina",
            "unknown": "Unknown",
            "west germany": "Germany",
            "east germany": "Germany"
        }

    def _clean_country_name(self, raw_country_name):
        """
        Standardizes country names using an internal predefined map.
        This is a helper method, prefixed with '_' to indicate it's internal.
        """
        if not raw_country_name:
            return None

        # Get the map each time to avoid issues if the map were to be mutable and changed elsewhere
        country_map = self._get_country_standardization_map() 
        cleaned_name = raw_country_name.strip().lower()

        standardized_name = country_map.get(cleaned_name)

        if standardized_name:
            return standardized_name
        else:
            # Fallback: Capitalize each word if not in map
            return ' '.join(word.capitalize() for word in raw_country_name.strip().split())


    def create_temp_countries_table(self):
        """
        Create a temporary countries table in the PostgreSQL database from the
        'country' column of the temporary Netflix titles repository, including cleaning.
        """
        temp_netflix_titles_repo = TempNetflixTitlesRepository()
        records = temp_netflix_titles_repo.get_all() # Retrieves all records from the temporary Netflix titles repository.

        countries_list = []
        
        for i, record in enumerate(records):

            print(f"\nProcessing Netflix record {i+1}/{len(records)}: Show ID '{record.get('show_id', 'N/A')}',Title: '{record.get('title', 'N/A')}'") # Added print  # Debugging output to track progress
            
            # Check if the 'country' field exists and is not 'unknown'
            if record.get("country"): 
                # Split the country string by commas if multiple countries are listed
                raw_country_names = record["country"].split(",")

                for country_name in raw_country_names:
                    # Clean and standardize the country name using the internal helper method
                    cleaned_name = self._clean_country_name(country_name)
                    # Add to list only if cleaned name is valid and not already present
                    if cleaned_name and cleaned_name not in countries_list: 
                        countries_list.append(cleaned_name)

        # Remove duplicates (already handled by 'if cleaned_name not in countries_list' for efficiency)
        # `set()` conversion for ensuring no duplicates
        countries_list = list(set(countries_list))
        countries_list.sort() # Sort the list alphabetically
        print(f"\nFound {len(countries_list)} unique countries in the temporary Netflix titles repository.")

        # Create Pandas DataFrame with 'description' and 'processed' columns
        country_df = pd.DataFrame(countries_list, columns=["description"]) 
        country_df["processed"] = False 

        # Define table and schema names
        table_name = "temp_countries"
        schema = "public"

        # Construct connection string and save DataFrame to PostgreSQL
        conn_string = f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
        engine = create_engine(conn_string)
        country_df.to_sql(name=table_name, con=engine.connect(), schema=schema, if_exists="replace", index=False)
        print(f"Successfully saved data to table '{table_name}' in schema '{schema}'.")

    def populate_countries_table_from_temp_table(self):
        """
        Fill in the main 'countries' table with country names from the temporary 'temp_countries' table.
        """
        temp_country_repo = TempCountriesRepository()
        # Get unprocessed countries from the temporary repository
        countries_to_process = temp_country_repo.get_unprocessed_countries() 

        country_repo = CountriesRepository() 

        for record in countries_to_process:
            print("\nProcessing record: ", record)

            # Access the 'description' column from the temp_countries record
            country_name_from_temp = record.get("description") 

            # Clean and standardize the country name using the internal helper method
            clean_country_name = self._clean_country_name(country_name_from_temp) 
            
            if not clean_country_name:
                print(f"Skipping record as cleaned country name is empty: {record}")
                continue

            print(f"Standardized country name from temp table: '{clean_country_name}'")

            # Check if the standardized country already exists in the main 'countries' table
            existing_country = country_repo.get_by_description(description=clean_country_name) 
            
            if not existing_country:
                # Create a new record if it doesn't exist
                record_created = country_repo.create(
                    {
                        "description": clean_country_name, 
                    }
                )
                print(f"Created new country: {record_created}")
                print(f"country_id: {record_created['country_id']}")
            else:
                # Print details if the country already exists
                print(f"Country already exists: {existing_country[0]['description']} (ID: {existing_country[0]['country_id']})") 

            print("\n")
            # Update the 'processed' flag in the temporary countries table
            temp_country_repo.update_processed(clean_country_name) 
            print(f"Updated temp_countries table: '{clean_country_name}' marked as processed.")