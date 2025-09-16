"""
Countries repository for Netflix package
"""

from repositories.base_repository import BaseRepository


class CountriesRepository(BaseRepository):
    """
    Repository for managing country records
    """

    def __init__(self):
        super().__init__(table_name="public.countries", id_column="country_id")

    def get_by_description(self, description=None):
        """
        Search for a country by its description (name).

        Args:
            description (str): The country name (description) to search for.

        Returns:
            list: List of matching country records.
        """
        conditions = []
        params = []

        if description:
            # The column storing the country name is 'description'.
            conditions.append("description ILIKE %s")
            params.append(f"%{description}%")

        if not conditions:
            return []

        where_clause = " AND ".join(conditions)

        try:
            cursor = self.db.get_dict_cursor()
            query = f"SELECT * FROM {self.table_name} WHERE {where_clause}"
            cursor.execute(query, params)
            return cursor.fetchall()
        except Exception as e:
            print(f"Error searching for country by description: {e}")
            raise
        finally:
            if cursor:
                cursor.close()

    def create(self, data):
        """
        Creates a new country record.

        Args:
            data (dict): A dictionary containing country data. Expected keys: 'description'.

        Returns:
            dict: The created country record.
        """
        # Ensure that the 'description' key is present in the data for insertion.
        if "description" not in data:
            raise ValueError("Data for country creation must contain 'description'.")

        return super().create(data)

    def get_all(self):
        """
        Retrieves all countries from the countries table.
        Returns:
            list: A list of all country records.
        """
        try:
            cursor = self.db.get_dict_cursor()
            query = f"SELECT * FROM {self.table_name} ORDER BY description ASC"
            cursor.execute(query)
            return cursor.fetchall()
        except Exception as e:
            print(f"Error retrieving all countries: {e}")
            raise
        finally:
            if cursor:
                cursor.close()