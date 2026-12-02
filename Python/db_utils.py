import sqlite3
from sqlite3 import Error
from sqlite3 import dbapi2 as sqlite
import csv

# PLEASE DESCRIBE - Establishes a connection to a given SQLite database. This is the base function needed to connect to the ibotta.db file
def create_connection(db_file):
    conn = None
    try:
        conn = sqlite3.connect(db_file)
    except Error as e:
        print(e)

    return conn

# PLEASE DESCRIBE - Executes a given query on the database connection created from the create_connection function. It prints all of the rows from the query returns the number of rows in the query.
def db_query(conn, query):
    cur = conn.cursor()
    cur.execute(query)
    rows = cur.fetchall()

    for row in rows:
        print(row)

    return len(rows)

# PLEASE DESCRIBE - Returns a list of column names for the given table provided.
def db_getinfo(conn, tbl_name):
    cur = conn.cursor()
    cur.execute("SELECT * FROM " + tbl_name)
    column_name_list = [tuple[0] for tuple in cur.description]

    return column_name_list

# PLEASE DESCRIBE - Appends data from a given csv file to a given table in the ibotta.db file
def loadcsv(conn, file_name, tbl_name):
    # PLEASE DESCRIBE - Opens the given CSV file and prepares a SQL query to insert that file's data into the given table.
    csv_file = open(file_name)
    csv_reader = csv.DictReader(csv_file)
    insert_sql = 'INSERT INTO ' + tbl_name + ' (' + ','.join(csv_reader.fieldnames) + ') VALUES (' + ','.join(['?'] * len(csv_reader.fieldnames))+ ')'
    # PLEASE DESCRIBE - Creates a list of lists where each inner list contains the values of a single row from the given CSV file. Then using the executemany() function, each inner list is appended to the provided table in the ibotta.db file.
    values = []
    for datarow in csv_reader:
        row_values = []
        for field in csv_reader.fieldnames:
            #Added this portion to handle NaN values in CSV file. Without this, NaN values are uploaded as "" instead of NaN
            value = datarow[field]
            row_values.append(None if value == "" else value)
        values.append(row_values)
    conn.executemany(insert_sql, values)
    conn.commit()

# User created functions for part 2
########################

#1) What is the total counts of offer activations for each customer?

# To get the count of offer activations for each customer, I can simply get a count of rows where the ACTIVATED column is not null grouped by each customer in the CUSTOMER_OFFERS table.
def part2Question1(conn):

    query = '''
            SELECT
            CUSTOMER_ID,
            COUNT(OFFER_ID) AS OFFER_ACTIVATIONS
            FROM CUSTOMER_OFFERS
            WHERE ACTIVATED IS NOT NULL
            GROUP BY CUSTOMER_ID

'''
    return db_query(conn, query)

#2) Provide a list of customers that who haven't activated an offer in the last couple months?

# For this query, I used a CTE to find the latest activation date by customer, then filtered where this date was less than 2 months from today. I noticed that the latest transaction in this data was from 2021, so that is why no values appear in the query. If there's a specific date you would like to use as the upper bound in the filter, you can replace the "DATE('now', '-2 months')" with that date.
def part2Question2(conn):

    query = '''
            WITH LAST_ACTIVATION AS (
            
            SELECT
            CUSTOMER_ID,
            MAX(ACTIVATED) AS LAST_ACTIVATION_DATE
            FROM CUSTOMER_OFFERS
            GROUP BY CUSTOMER_ID)

            SELECT 
            CUSTOMER_ID
            FROM LAST_ACTIVATION
            WHERE LAST_ACTIVATION_DATE < DATE('now', '-2 months')


'''
    return db_query(conn, query)


# 3) What is the conversion rate of activated to complete for each customer?

# Using the CUSTOMER_OFFERS table, we can find the conversion rate by counting the verified dates and dividing them by the count of activation dates grouped by customer. The COUNT() function does not include nulls by default, so we do not need a separate table to filter for where the VERIFIED field is not null.

def part2Question3(conn):

    query = '''
           
    SELECT
    CUSTOMER_ID,
    ROUND(COUNT(VERIFIED) / COUNT(*), 2) * 100.0 AS CONVERSION_RATE_PERCENT
    FROM CUSTOMER_OFFERS
    WHERE ACTIVATED IS NOT NULL 
    GROUP BY CUSTOMER_ID
'''
    return db_query(conn, query)

# 4) What is the total amount of redemption for each customer?

# To find the total amount redeemed by customer, we need to use the CUSTOMER_OFFER_REDEMPTIONS table to find how many times a given offer was redeemed by a customer. Using the VERIFIED_REDEMPTION_COUNT field as the offer redemption amount, we can multiply this by the OFFER_AMOUNT field to find a total amount of redemption per transaction. Once the total amount of redemption is found per transaction, we can sum these amounts grouped by customer id using the CUSTOMER_OFFER_ID field to join to the CUSTOMER_OFFERS table. A left join is used here to include any customers that do not have a verified redemption.

def part2Question4(conn):

    query = '''

    SELECT
    CO.CUSTOMER_ID,
    COALESCE(ROUND(SUM(COR.VERIFIED_REDEMPTION_COUNT * COR.OFFER_AMOUNT), 2), 0) AS TOTAL_REDEMPTION_AMOUNT
    FROM CUSTOMER_OFFERS CO
    LEFT JOIN CUSTOMER_OFFER_REDEMPTIONS COR ON CO.ID = COR.CUSTOMER_OFFER_ID
    GROUP BY CO.CUSTOMER_ID
           
 '''
    return db_query(conn, query)