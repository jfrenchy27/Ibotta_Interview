
import db_utils
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "Database" / "ibotta.db"
CSV_FOLDER = PROJECT_ROOT / "CSV_data"


def main():

    #Establish connection to the ibotta.db file 
    conn = db_utils.create_connection(DATABASE_PATH)

    #Find all of the csv file paths and db table names in the CSV_data folder. (I removed the row count from the file names and ensured the file names aligned to the corresponding database in ibotta.db to make this easier)
    csv_folder = Path(CSV_FOLDER)
    csv_path = [str(path) for path in csv_folder.glob("*.csv")]
    csv_names = [file.stem for file in csv_folder.glob("*.csv")]

    #For each csv file, append the data to the corresponding table (using the loadcsv() function) in the ibotta.db file and print the length of the table to ensure data is populated
    for file, name in zip(csv_path, csv_names):

        db_utils.loadcsv(conn, file, name)

        #Print the number of rows in the table after inserting the data
        print('Table Length Above ^', db_utils.db_query(conn, 'SELECT count(*) FROM ' + name))

#Separate function to run the sql questions for Part 2 (Queries can be found in the db_utils.py file)
def sql_questions():

    conn = db_utils.create_connection(f"for_candidate\\Database\\ibotta.db")

    print('Part 2 Question 1:') 
    db_utils.part2Question1(conn)

    print('Part 2 Question 2:') 
    db_utils.part2Question2(conn)

    print('Part 2 Question 3:') 
    db_utils.part2Question3(conn)

    print('Part 2 Question 4:') 
    db_utils.part2Question4(conn)




#run main
if __name__ == '__main__':
    main()
    # sql_questions()
