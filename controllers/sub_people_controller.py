import json
import pandas as pd
from sqlalchemy import create_engine

from config import DB_CONFIG

from repositories.temp_netflix_titles_repository import TempNetflixTitlesRepository
from repositories.temp_people_repository import TempPeopleRepository
from repositories.people_repository import PeopleRepository

from controllers.common_controller import CommonController

class SubPeopleController:

    def __init__(self, type = 1):
       """
        type 1: Directors
        type 2: Actors
        """
       self.mode_type = type
       if type == 1:
           self.temp_table_name = "temp_people_directors"
           self.table_name = "directors"
           self.id_column = "director_id"
       elif type == 2:  
           self.table_name = "actors"
           self.temp_table_name = "temp_people_actors"
           self.id_column = "actor_id"


    def create_temp_people_table(self):
        """
        Create a temporary people table in the PostgreSQL database from the temporary Netflix titles repository.
        """

        # Create a list of people from the temporary Netflix titles repository (directors and cast)
        temp_netflix_titles_repo = TempNetflixTitlesRepository()
        records = temp_netflix_titles_repo.get_all()

        people_list = []
        
        for record in records:

            # Print the record
            print("\n", record)

            if self.mode_type == 1:
                # Check if the director field exists and is not None
                if record["director"] and record["director"] != "unknown":

                    # Split the director string by commas
                    raw_director_names = record["director"].split(",")

                    # Remove leading and trailing spaces from each name
                    for name in raw_director_names:
                        clean_name = name.strip()
                        people_list.append(clean_name)
            elif self.mode_type == 2:
                # Check if the cast field exists and is not None
                if record["cast"] and record["cast"] != "unknown":

                    # Split the cast string by commas
                    raw_cast_names = record["cast"].split(",")
                    
                    # Remove leading and trailing spaces from each name
                    for name in raw_cast_names:
                        clean_name = name.strip()
                        people_list.append(clean_name)
            else:
                raise ValueError("Invalid mode_type. Use 1 for directors or 2 for actors.")
        
        # Remove duplicates from the people list
        people_list = list(set(people_list))
        # Sort the list alphabetically
        people_list.sort()
        # Print the number of unique people found
        print(f"\nFound {len(people_list)} unique people in the temporary Netflix titles repository.")

        # Create Pandas DataFrame from the people list with two columns: name and processed.  The default value for processed is False
        people_df = pd.DataFrame(people_list, columns=["name"])
        people_df["processed"] = False

        # Save the DataFrame to a PostgreSQL database table
        table_name = self.temp_table_name
        schema = "public"

        conn_string = f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
        engine = create_engine(conn_string)
        people_df.to_sql(name=table_name, con=engine.connect(), schema=schema, if_exists="replace", index=False)
        print(f"Successfully saved data to table '{table_name}' in schema '{schema}'.")        

        


    def populate_sub_people_table_from_cast(self):
        """
        Fill in the people table with directors from the temporary Netflix titles repository.
        """
        # Get all records from the temporary Netflix titles repository
        temp_people_repo = TempPeopleRepository(table_name=self.temp_table_name)
        cast = temp_people_repo.get_unprocessed_people()

        # Iterate over the records
        for record in cast:
            # Print the record
            print("\n", record)

            # Check if the cast field exists and is not None
            if record["name"]:
                # Split the cast string by commas
                raw_cast_names = record["name"].split(",")
                # Remove leading and trailing spaces from each name
                cast_list = []
                for name in raw_cast_names:
                    clean_name = name.strip()
                    cast_list.append(clean_name)

                print(f"Cast list: {cast_list}")

                # Get the cast's first, middle and last names from Gemini
                for cast_name in cast_list:

                    # Find out if the person already exists in the people table
                    people_repo = PeopleRepository()
                    sub_people_repo = PeopleRepository(table_name=self.table_name, id_column=self.id_column)
                    
                    existing_people = people_repo.get_by_artistic_name(
                        artistic_name=cast_name
                    )
                    
                    if existing_people:
                        # If the person does not exist, create a new record

                        record_created = sub_people_repo.create(
                            {
                                self.id_column: existing_people[0]["person_id"]
                            }
                        )

                        print(f"Created new sub person: {record_created}")
                        print(f"sub person_id: {record_created[self.id_column]}")
                    else:
                        print(f"Person doesn't exists: {cast_name}")

                    print("\n")
                # Update the processed field in the temporary people repository
                print("Updated people temp table with processed name.")
                temp_people_repo.update_processed(record["name"])