import json
import pandas as pd
from sqlalchemy import create_engine
from copy import copy

from config import DB_CONFIG

from repositories.temp_netflix_titles_repository import TempNetflixTitlesRepository
from repositories.many_to_many_repository import Many2ManyRepository
from repositories.base_repository import BaseRepository

from controllers.common_controller import CommonController

class Many2ManyController:

    def __init__(self, table_m2m_name="countries"):
        self.m2m_name = table_m2m_name
        self.m2m_table_name = table_m2m_name
        self.own_table_id = "description"
        self.m2m_sing_name = table_m2m_name[:-3] + "y" if table_m2m_name.endswith("ies") else table_m2m_name[:-1]
        self.og_table_id = self.m2m_sing_name + "_id"
        if table_m2m_name == "actors":
            self.m2m_table_name = "people"
            self.og_table_id = "person_id"
            self.m2m_temp_name = "cast"
            self.own_table_id = "artistic_name"
        elif table_m2m_name == "directors":
            self.m2m_table_name = "people"
            self.og_table_id = "person_id"
            self.m2m_temp_name = "director"
            self.own_table_id = "artistic_name"
        elif table_m2m_name == "categories":
            self.m2m_temp_name = "listed_in"
        elif table_m2m_name == "countries":
            self.m2m_temp_name = "country"
        else:
            raise ValueError("Invalid many-to-many table name provided. Valid options are: 'actors', 'directors', 'categories', 'countries'.") 
        self.m2m_temp_table = f"temp_{self.m2m_name}_titles"
        self.m2m_table = f"{self.m2m_name}_titles"
         
    def create_temp_m2m_table(self):
        """
        Create a temporary people table in the PostgreSQL database from the temporary Netflix titles repository.
        """

        # Create a list of people from the temporary Netflix titles repository (directors and cast)
        temp_netflix_titles_repo = TempNetflixTitlesRepository()
        records = temp_netflix_titles_repo.get_all()

        m2m_list = []
        
        for record in records:
            item_dict = {
                "title_name": None,
                "title_code": None,
                self.m2m_sing_name: None,
            }
            # Print the record
            print("\n", record)
            if record["title"]: item_dict["title_name"] = record["title"].strip()
            if record["show_id"]: item_dict["title_code"] = record["show_id"].strip()

            # Check if the field exists and is not None
            if record[self.m2m_temp_name] and record[self.m2m_temp_name] != "unknown":

                # Split the director string by commas
                raw_items = record[self.m2m_temp_name].split(",")

                # Remove leading and trailing spaces from each name
                for item in raw_items:
                    clean_item = item.strip()
                    if not clean_item:
                        continue
                    item_dict[self.m2m_sing_name] = clean_item
                    m2m_list.append(item_dict.copy())

        # Print the number of unique people found
        print(f"\nFound {len(m2m_list)} unique {self.m2m_name} in the temporary Netflix titles repository.")

        # Create Pandas DataFrame from the people list with two columns: name and processed.  The default value for processed is False
        people_df = pd.DataFrame(m2m_list)
        people_df["processed"] = False

        # Save the DataFrame to a PostgreSQL database table
        table_name = self.m2m_temp_table
        schema = "public"

        conn_string = f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
        engine = create_engine(conn_string)
        people_df.to_sql(name=table_name, con=engine.connect(), schema=schema, if_exists="replace", index=False)
        print(f"Successfully saved data to table '{table_name}' in schema '{schema}'.")        

        


    def populate_m2m_table_from_temp_table(self):
        """
        Fill in the m2m tables with items from the temporary Netflix titles repository.
        """
        # Get all records from the temporary Netflix titles repository
        m2m_repo = Many2ManyRepository(self.m2m_name)
        records = m2m_repo.get_unprocessed_records()

        # Iterate over the records
        for record in records:
            # Print the record
            print("\n", record)

            # Check if the field exists
            if record:
                print(f"Title-{self.m2m_sing_name} being added: {record}")
                
                title_repo = BaseRepository(table_name="public.titles")
                item_repo = BaseRepository(table_name=f"public.{self.m2m_table_name}")                 
                
                name_id = self.m2m_sing_name + "_id"
                new_record = {
                    "title_id": title_repo.get_by_field(field_name="code", field_value=record["title_code"])[0]["title_id"],
                    name_id: item_repo.get_by_field(field_name=self.own_table_id, field_value=record[self.m2m_sing_name])[0][self.og_table_id]
                }

                record_created = m2m_repo.create(new_record)

                print(f"Created new title-{self.m2m_sing_name}: {record_created}")
                print(f"title_id: {record_created['title_id']}")
                

                print("\n")
                # Update the processed field in the temporary people repository
                print("Updated title temp table with processed name.")
                m2m_repo.update_processed(record["title_code"], record[self.m2m_sing_name])