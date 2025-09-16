import json
import pandas as pd
from sqlalchemy import create_engine

from config import DB_CONFIG

from repositories.temp_netflix_titles_repository import TempNetflixTitlesRepository
from repositories.temp_category_repository import TempCategoryRepository
from repositories.category_repository import CategoryRepository
from controllers.common_controller import CommonController



class CategoryController:

    def __init__(self):
        pass 

    def create_temp_categories_table(self):
        """
        Create a temporary category table in the PostgreSQL database from the temporary Netflix titles repository.
        """

        # Create a list of categories from the temporary Netflix titles repository (listed_in)
        temp_netflix_titles_repo = TempNetflixTitlesRepository()
        categories = temp_netflix_titles_repo.get_all()

        categories_list = []
        
        for category in categories:

            # Print the record
            print("\n", category)

            # Check if the category field exists and is not None
            if category["listed_in"] and category["listed_in"] != "unknown":

                # Split the category string by commas
                raw_category_names = category["listed_in"].split(",")

                # Remove leading and trailing spaces from each category
                for category in raw_category_names:
                    clean_name = category.strip()
                    categories_list.append(clean_name)


        # Remove duplicates from the categories list
        categories_list = list(set(categories_list))
        # Sort the list alphabetically
        categories_list.sort()
        # Print the number of unique categories found
        print(f"\nFound {len(categories_list)} unique categories in the temporary Netflix titles repository.")

        # Create Pandas DataFrame from the categories list with two columns: category and processed. The default value for processed is False
        category_df = pd.DataFrame(categories_list, columns=["category"])
        category_df["processed"] = False

        # Save the DataFrame to a PostgreSQL database table
        table_name = "temp_categories"
        schema = "public"

        conn_string = f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
        engine = create_engine(conn_string)
        category_df.to_sql(name=table_name, con=engine.connect(), schema=schema, if_exists="replace", index=False)
        print(f"Successfully saved data to table '{table_name}' in schema '{schema}'.")        



    def populate_categories_table_from_temp_table(self):
        """
        Fill in the categories table with categories from the temporary category table.
        """
        # Get all records from the temporary category repository.
        temp_category_repo = TempCategoryRepository()
        categories_to_process = temp_category_repo.get_unprocessed_categories()

        # define values to exclude from processing
        exclude_categories = {"unknown", ""}

        # Iterate over the records
        for record in categories_to_process:
            # Print the record fetched from temp_categories
            print(f"\nProcessing record from temp_categories: {record}")

            category_name_from_temp = record.get("category") 
            
            # Basic validation for the category name
            if not category_name_from_temp or category_name_from_temp.strip().lower() == "unknown":
                print(f"Skipping record due to missing, empty or 'unknown' category field: {record}")
                continue # Skip to the next record

            # Strip leading/trailing whitespace
            clean_category_name = category_name_from_temp.strip()

            print(f"Cleaned category name: '{clean_category_name}'")

            # Find out if the category already exists in the main 'categories' table
            category_repo = CategoryRepository()
            
            # Call get_by_name with the single clean category name
            existing_category = category_repo.get_by_category(category=clean_category_name) 
            
            if not existing_category:
                # If the category does not exist, create a new record
                # The 'description' column is where the category name goes in your 'categories' table
                record_created = category_repo.create(
                    {
                        "description": clean_category_name, 
                    }
                )
                print(f"Created new category: {record_created}")
                print(f"Category ID for new record: {record_created['category_id']}")
            else:
                # Assuming existing_category is a list of dicts, take the first one
                print(f"Category already exists: '{existing_category[0].get('description')}' (ID: {existing_category[0].get('category_id')})") 

            print("\n")
            # Update the processed field in the temporary category repository
            # This marks the record in temp_categories as processed.
            temp_category_repo.update_processed(clean_category_name)
            print(f"Updated temp_categories table: '{clean_category_name}' marked as processed.")
