"""
Temp countries repository for Netflix package
"""

from repositories.base_repository import BaseRepository


class TempCountriesRepository(BaseRepository):
    """
    Repository for managing temporary country records
    """

    def __init__(self):
        super().__init__(table_name="public.temp_countries", id_column="id")
    
    def get_unprocessed_countries(self):
        """
        Retrieve records with unprocessed countries in the temporary countries table.
        """
        try:
            cursor = self.db.get_dict_cursor()
            # Fetch all columns where 'processed' is false, ordered by description.
            # The column storing the country name in temp_countries is 'description'
            cursor.execute(
                f'SELECT * FROM {self.table_name} WHERE processed = false ORDER BY description ASC'
            )
            return cursor.fetchall()
        except Exception as e:
            print(f"Error getting unprocessed country records: {e}")
            raise
        finally:
            if cursor:
                cursor.close()

    def get_all_countries(self):
        """
        Retrieves all countries from the temp_countries table, regardless of their processed status.
        This is useful for debugging or re-populating if data was cleared.
        """
        try:
            cursor = self.db.get_dict_cursor()
            query = f"SELECT * FROM {self.table_name} ORDER BY description ASC"
            cursor.execute(query)
            return cursor.fetchall()
        except Exception as e:
            print(f"Error retrieving all records from temp_countries table: {e}")
            raise
        finally:
            if cursor:
                cursor.close()

    def update_processed(self, country_description: str):
        """
        Update the processed status of a country by its description (name).
        """
        try:
            cursor = self.db.get_cursor() 
            cursor.execute(
                f"UPDATE {self.table_name} SET processed = true WHERE description = %s",
                (country_description,) # Pass parameters as a tuple
            )
            self.db.commit() # Commit the transaction to apply changes
        except Exception as e:
            self.db.rollback() # Rollback on error
            print(f"Error updating processed status for country '{country_description}': {e}")
            raise
        finally:
            if cursor:
                cursor.close()