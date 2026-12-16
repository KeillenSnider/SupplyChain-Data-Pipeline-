#File is used to transform the data extracted from the API and cleans/validates the data for analysis

#Used for data manipulation and analysis
import pandas as pd

def transformData(products):

    #Normalize the JSON data into a table and keep the columns that are needed for analysis
    #Single brackets are used for selecting a column in pandas and the doulbe brackets are for the list of columns needed
    #Rename all columns to snake_case for SQL
    #Raise an error if any columns are renamed to something not in the table
    table = pd.json_normalize(products)[["id", "title", "price", "stock", "brand", "sku", "weight", "shippingInformation", "minimumOrderQuantity",
                   "dimensions.width", "dimensions.height", "dimensions.depth", "meta.createdAt", "meta.updatedAt"]].rename(columns={
                       "shippingInformation": "shipping_information", "minimumOrderQuantity": "minimum_order_quantity",
                        "dimensions.width": "dimensions_width", "dimensions.height": "dimensions_height", "dimensions.depth": "dimensions_depth",
                        "meta.createdAt": "created_at", "meta.updatedAt": "updated_at"}, errors='raise')

    #Change data types for the columns that need to be changed and if an error occurs, coerce the value to NaT
    table["created_at"] = pd.to_datetime(table["created_at"], errors='coerce')
    table["updated_at"] = pd.to_datetime(table["updated_at"], errors='coerce')

    #Check for Na feilds and fill with unknown if any are found
    table["brand"] = table["brand"].fillna("Unknown")

    #Check for duplicates in the table and drop them if any are found and keep the first instance of the duplicate
    table = table.drop_duplicates(subset="id", keep="first")

    #Rules for Validation of the data
    #Make sure the price is positive, Stock is positive, Updated is greater than created, and SKU is unique
    valid = (table["price"] > 0) & (table["stock"] >= 0) & (table["updated_at"] >= table["created_at"]) & (~table["sku"].duplicated(keep="first"))

    #What rows are invaild(Stored them)
    rejected = table[~valid]

    #Keep the validated data
    table = table[valid]

    return table, rejected