"""
Temp people repository for Netflix package
"""

from repositories.base_repository import BaseRepository


class TempPeopleRepository(BaseRepository):
    """
    Repository for managing people records
    """

    def __init__(self, table_name="public.temp_people"):
        super().__init__(table_name=table_name)
    
    def get_unprocessed_people(self):
        """
        Retrieve records with unprocessed people in the temporary people table.
        """
        try:
            cursor = self.db.get_dict_cursor()
            cursor.execute(
                f'SELECT * FROM {self.table_name} WHERE processed = false'
            )
            return cursor.fetchall()
        except Exception as e:
            print(f"Error getting unprocessed records: {e}")
            raise
        finally:
            if cursor:
                cursor.close()

    def update_processed(self, name: str):
        """
        Update the processed status of a person by name.
        """

        try:
            cursor = self.db.get_dict_cursor()
            sql_friendly_name = name.replace("'", "''")  # Escape single quotes
            cursor.execute(
                f"UPDATE {self.table_name} SET processed = true WHERE \"name\" = \'{sql_friendly_name}\'"
            )
            self.db.commit()
        except Exception as e:
            print(f"Error updating processed: {e}")
            raise
        finally:
            if cursor:
                cursor.close()