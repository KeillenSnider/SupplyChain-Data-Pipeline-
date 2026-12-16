import extract
import transform
import load
import logging

#For the level do not show DEBUG
#For format show the time, level, and message
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

def main():

    #Extract the data from the API and save it to a JSON file
    products = extract.extractData()

    #Transform the data and clean/validate it for analysis
    table, rejected = transform.transformData(products)

    #Load the data into the database and save how many rows where loaded into the database
    totalChanges = load.loadData(table)

    #How many products where pulled from the API in extract.py
    logging.info(f"Pulled {len(products)} products from the API")

    #How many duplicates where dropped in transform.py
    logging.info(f"Dropped {len(products) - len(table) - len(rejected)} duplicates from the data")

    #How many rows where rejected in transform.py
    if len(rejected) > 0:
        logging.warning(f"Rejected {len(rejected)} rows due to validation errors, please check the rejected data for more information")
    else:
        logging.info(f"Rejected {len(rejected)} rows due to validation errors")

    #How many rows where loaded into the database in load.py
    logging.info(f"Loaded {totalChanges} rows into the database")

if __name__ == "__main__":
    main()