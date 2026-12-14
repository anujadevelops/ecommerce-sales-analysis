
from src.data_processing import process_data
from database.db_manager import save_data_to_database, verify_database


def main():
    print("Starting data processing...")

    sales_data, product_data = process_data()

    print("Saving data to SQLite database...")

    save_data_to_database(sales_data, product_data)

    print("Verifying database...")

    verify_database()

    print("Database build completed successfully!")


if __name__ == "__main__":
    main()
