"""
Temp many to many tables repository for Netflix package
"""

from repositories.base_repository import BaseRepository


class Many2ManyRepository(BaseRepository):
    """
    Repository for managing many to many relationship tables
    """

    def __init__(self, table_m2m_name="actors"):
        self.m2m_name = table_m2m_name
        self.m2m_sing_name = table_m2m_name[:-3] + "y" if table_m2m_name.endswith("ies") else table_m2m_name[:-1] 
        self.m2m_temp_table = f"temp_{self.m2m_name}_titles"
        self.m2m_full_table_name = f"public.{self.m2m_name}_titles"
        super().__init__(table_name = self.m2m_full_table_name)
    
    def get_unprocessed_records(self):
        """
        Retrieve records with unprocessed people in the temporary people table.
        """
        try:
            cursor = self.db.get_dict_cursor()
            cursor.execute(
                f'SELECT * FROM {self.m2m_temp_table} WHERE processed = false'
            )
            return cursor.fetchall()
        except Exception as e:
            print(f"Error getting unprocessed records: {e}")
            raise
        finally:
            if cursor:
                cursor.close()

    def update_processed(self, code: str, item: str):
        """
        Update the processed status of a person by name.
        """
        sql_friendly_item = item.replace("'", "''")  # Escape single quotes for SQL
        try:
            cursor = self.db.get_dict_cursor()
            cursor.execute(
                f"UPDATE {self.m2m_temp_table} SET processed = true WHERE title_code = \'{code}\' AND {self.m2m_sing_name} = \'{sql_friendly_item}\'"
            )
            self.db.commit()
        except Exception as e:
            print(f"Error updating processed: {e}")
            raise
        finally:
            if cursor:
                cursor.close()