"""
Category repository for Netflix package
"""

from repositories.base_repository import BaseRepository


class CategoryRepository(BaseRepository):
    """
    Repository for managing category records
    """

    def __init__(self):
        super().__init__(table_name="public.categories", id_column="category_id")

    def get_by_category(self, category=None):
        """
        Search for category by name (description).

        Args:
            category (str): Category name (description) to search for.
            
        Returns:
            list: List of matching category records.
        """
        conditions = []
        params = []

        if category: # Use the 'category' parameter
            conditions.append("description = %s")
            params.append(f"%{category}%") # Changed from 'name' to 'category'

        if not conditions:
            return []

        where_clause = " AND ".join(conditions)

        try:
            cursor = self.db.get_dict_cursor()
            query = f"SELECT * FROM {self.table_name} WHERE {where_clause}"
            cursor.execute(query, params)
            return cursor.fetchall()
        except Exception as e:
            print(f"Error searching for category by name: {e}")
            raise
        finally:
            if cursor:
                cursor.close()

    def create(self, data):
        """
        Creates a new category record.
        Args:
            data (dict): A dictionary containing category data. Expected keys: 'description'.
        Returns:
            dict: The created category record.
        """
        # Ensure that the 'description' key is present in the data for insertion
        if "description" not in data:
            raise ValueError("Data for category creation must contain 'description'.")

        # BaseRepository's create method should handle the actual insertion
        return super().create(data)

    def get_all(self):
        """
        Retrieves all categories from the categories table.
        Returns:
            list: A list of all category records.
        """
        try:
            cursor = self.db.get_dict_cursor()
            query = f"SELECT * FROM {self.table_name} ORDER BY description ASC"
            cursor.execute(query)
            return cursor.fetchall()
        except Exception as e:
            print(f"Error retrieving all categories: {e}")
            raise
        finally:
            if cursor:
                cursor.close()