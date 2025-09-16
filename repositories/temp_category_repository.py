"""
Temp category repository for Netflix package
"""

from repositories.base_repository import BaseRepository


class TempCategoryRepository(BaseRepository):
    """
    Repository for managing category records
    """

    def __init__(self):
        super().__init__(table_name="public.temp_categories")
    
    def get_unprocessed_categories(self):
        """
        Retrieve records with unprocessed categories in the temporary categories table.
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

    def update_processed(self, category: str):
        """
        Update the processed status of a category.
        """

        try:
            cursor = self.db.get_dict_cursor()
            sql_friendly_name = category.replace("'", "''")  # Escape single quotes
            cursor.execute(
                f"UPDATE {self.table_name} SET processed = true WHERE \"category\" = \'{sql_friendly_name}\'"
            )
            self.db.commit()
        except Exception as e:
            print(f"Error updating processed: {e}")
            raise
        finally:
            if cursor:
                cursor.close()