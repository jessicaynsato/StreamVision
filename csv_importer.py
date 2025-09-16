from controllers.csv_controller import CSVController
from controllers.temp_netflix_titles_controller import TempNetflixTitlesController
from controllers.people_controller import PeopleController
from controllers.sub_people_controller import SubPeopleController
from controllers.titles_controller import TitlesController
from controllers.category_controller import CategoryController
from controllers.countries_controller import CountriesController
from controllers.many_to_many_controller import Many2ManyController


def main():
    """
    Main function to import CSV data into the database and process it.

    The code was developed in stages, with each stage commented out after completion.
    """

    # # Define the path to the CSV file
    # csv_path = "input/netflix_titles.csv"

    # # Save CSV file in the database
    # print("Saving CSV to database...")

    # # Initialize the CSV handler
    # netflix_csv = CSVController(csv_path)
    # netflix_csv.save_csv_to_database(
    #     table_name="temp_netflix_titles",
    #     schema="public"
    # )


    # # Set missing directors
    # print("Setting missing directors...")
    # Initialize the temporary Netflix titles controller
    #temp_netflix_titles_controller = TempNetflixTitlesController()
    # temp_netflix_titles_controller.set_missing_directors()

    # Set missing actor
    # print("Setting missing actor...")
    # temp_netflix_titles_controller.set_missing_actor()

    # # Set missing country
    # print("Setting country ...")
    # temp_netflix_titles_controller.set_missing_country()

    # Create the temporary people table
    # print("Filling in the people table...")
    # people_controller = PeopleController()
    # people_controller.create_temp_people_table()
    # people_controller.populate_people_table_from_cast()

    # Create temporary people table for directors
    # print("Filling in the directors table...")
    # director_people_controller = SubPeopleController(1)
    # director_people_controller.create_temp_people_table()
    # director_people_controller.populate_sub_people_table_from_cast()

    # Create temporary people table for actors
    # print("Filling in the directors table...")
    # actor_people_controller = SubPeopleController(2)
    # actor_people_controller.create_temp_people_table()
    # actor_people_controller.populate_sub_people_table_from_cast()

    # Create temporary titles table
    # print("Filling in the titles table...")
    # titles_controller = TitlesController()
    # # titles_controller.create_temp_titles_table()
    # titles_controller.populate_title_table_from_temp()

    # Create the temporary categories table
    # print("Filling in the categories table...")
    # category_controller = CategoryController()
    # category_controller.create_temp_categories_table()
    # category_controller.populate_categories_table_from_temp_table()
 
    # Create the temporary countries table
    # print("Filling in the countries table...")
    # countries_controller = CountriesController()
    # countries_controller.create_temp_countries_table()
    # countries_controller.populate_countries_table_from_temp_table()

    # Create the temporary countries_title table
    # print("Filling in the countries-title table...")
    # countries_controller = Many2ManyController("countries")
    # countries_controller.create_temp_m2m_table()
    # countries_controller.populate_m2m_table_from_temp_table()

    # Create the temporary actors_title table
    # print("Filling in the category-title table...")
    # actors_controller = Many2ManyController("actors")
    # actors_controller.create_temp_m2m_table()
    # actors_controller.populate_m2m_table_from_temp_table()

    # Create the temporary directors_title table
    # print("Filling in the directors_title table...")
    # directors_controller = Many2ManyController("directors")
    # directors_controller.create_temp_m2m_table()
    # directors_controller.populate_m2m_table_from_temp_table()

    # Create the temporary categories_title table
    print("Filling in the category-title table...")
    categories_controller = Many2ManyController("categories")
    # categories_controller.create_temp_m2m_table()
    categories_controller.populate_m2m_table_from_temp_table()


if __name__ == "__main__":
    main()
