#Creates a table and inserted date into the tables and returns how many rows loaded

#Used to connect to the database and insert data into the tables
import sqlite3

def loadData(table):

    #Load the table
    load = table.copy()

    #Change the date time to a string so it can be inserted into the database in the correct timezone format
    load["created_at"] = load["created_at"].dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    load["updated_at"] = load["updated_at"].dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")

#Connect to the database and create a cursor to execute SQL commands
    conn = sqlite3.connect("data/products.db")
    cur = conn.cursor()

    #Create the table if it has not been created
    cur.execute("""
        CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY,
            title TEXT,
            price REAL,
            stock INTEGER,
            brand TEXT,
            sku TEXT,
            weight INTEGER,
            shipping_information TEXT,
            minimum_order_quantity INTEGER,
            dimensions_width REAL,
            dimensions_height REAL,
            dimensions_depth REAL,
            created_at TEXT,
            updated_at TEXT
        )
    """)

    #Insert the data into the table and if the id already exists, replace the row with the new data
    #ON CONFLICT is used iof the row exists so it will overwrite the row with the new data instead of throwing an error
    #Exclude is the data you are trying to insert and it will overwrite the old data
    #Only overwrite the row if the updated_at is greater than the old updated_at
    #Load in all the data as an array and insert the values into the table
    cur.executemany("""

        INSERT INTO products(id, title, price, stock, brand, sku, weight, shipping_information, minimum_order_quantity, 
                            dimensions_width, dimensions_height, dimensions_depth, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)

        ON CONFLICT(id) DO UPDATE SET title = excluded.title, price = excluded.price, stock = excluded.stock, brand = excluded.brand, sku = excluded.sku,weight = excluded.weight, 
                shipping_information = excluded.shipping_information, minimum_order_quantity = excluded.minimum_order_quantity, dimensions_width = excluded.dimensions_width, 
                dimensions_height = excluded.dimensions_height, dimensions_depth = excluded.dimensions_depth, created_at = excluded.created_at, updated_at = excluded.updated_at
                WHERE excluded.updated_at > products.updated_at
    """, load.values.tolist())

    #How many changes where made
    totalChanges = conn.total_changes

    #Commit the changes to the database and close the connection
    conn.commit()
    conn.close()

    return totalChanges

