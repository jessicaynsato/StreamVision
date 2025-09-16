import json
import pandas as pd
from sqlalchemy import create_engine

from config import DB_CONFIG

from repositories.temp_netflix_titles_repository import TempNetflixTitlesRepository
from repositories.temp_titles_repository import TempTitlesRepository
from repositories.base_repository import BaseRepository

class TitlesController:

    def __init__(self):
        pass 


    def create_temp_titles_table(self):
        """
        Create a temporary title table in the PostgreSQL database from the temporary Netflix titles repository.
        """

        # Create a list of people from the temporary Netflix titles repository (directors and all_titles)
        temp_netflix_titles_repo = TempNetflixTitlesRepository()
        records = temp_netflix_titles_repo.get_all()

        title_list = []
        
        for record in records:
            title_dict ={
                "name": None,
                "code": None,
                "release_year": None,
                "date_added": None,
                "description": None,
                "type": None,
                "duration_minutes": None,
                "total_seasons": None,
            }
            # Print the record
            print("\n", record)

            # Check if the name field exists and is not None
            if record["title"]: title_dict["name"] = record["title"].strip()
            if record["show_id"]: title_dict["code"] = record["show_id"].strip()
            if record["release_year"]: title_dict["release_year"] = int(record["release_year"])
            if record["date_added"]: title_dict["date_added"] = record["date_added"].strip()
            if record["description"]: title_dict["description"] = record["description"].strip()
            if record["rating"]: title_dict["rating"] = record["rating"].strip()
            if record["type"]: 
                title_dict["type"] = record["type"].strip()
                if record["type"] == "Movie":
                    title_dict["duration_minutes"] = int(record["duration"].split(' ')[0])  # Extract the number of minutes
                elif record["type"] == "TV Show":
                    title_dict["total_seasons"] = int(record["duration"].split(' ')[0])  # Extract the number of seasons
            title_list.append(title_dict)
        
        # Print the number of titles found
        print(f"\nFound {len(title_list)}  titles in the temporary Netflix titles repository.")

        # Create Pandas DataFrame from the people list with two columns: name and processed.  The default value for processed is False
        titles_df = pd.DataFrame(title_list)
        titles_df["processed"] = False

        # Save the DataFrame to a PostgreSQL database table
        table_name = "temp_titles"
        schema = "public"

        conn_string = f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
        engine = create_engine(conn_string)
        titles_df.to_sql(name=table_name, con=engine.connect(), schema=schema, if_exists="replace", index=False)
        print(f"Successfully saved data to table '{table_name}' in schema '{schema}'.")        

        


    def populate_title_table_from_temp(self):
        """
        Fill in the title table with title from the temporary Netflix titles repository.
        """
        # Get all records from the temporary Netflix titles repository
        temp_title_repo = TempTitlesRepository()
        all_titles = temp_title_repo.get_unprocessed_titles()

        # Iterate over the records
        for record in all_titles:
            # Print the record
            print("\n", record)

            # Check if the all_titles field exists and is not None
            if record["name"]:
                print(f"Title being added: {record}")

                # Find out if the title already exists in the tile table
                title_repo = TempTitlesRepository(table_name="public.titles")
                existing_title = title_repo.get_by_field(
                    field_name="code",
                    field_value=record["code"]
                )
                
                if not existing_title:
                    # If the title does not exist, create a new record
                    rating_repo = BaseRepository(table_name="public.ratings")
                    type_repo = BaseRepository(table_name="public.title_types")
                    
                    record["rating_id"] = rating_repo.get_by_field(field_name="code", field_value=record["rating"])[0]["rating_id"]
                    record["title_type_id"] = type_repo.get_by_field(field_name="description", field_value=record["type"])[0]["title_types_id"]
                    
                    del record["type"]
                    del record["processed"]
                    del record["rating"]
                    record_created = title_repo.create(record)

                    print(f"Created new person: {record_created}")
                    print(f"title_id: {record_created['title_id']}")
                else:
                    print(f"Title already exists: {existing_title[0]}")

                print("\n")
                # Update the processed field in the temporary people repository
                print("Updated title temp table with processed name.")
                temp_title_repo.update_processed(record["name"])