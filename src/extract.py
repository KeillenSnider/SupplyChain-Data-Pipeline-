#File is used to extract data from the API and save it to a JSON file


# Import requests and json for making HTTP requests and handling JSON data
import requests
import json

#Function to extract data from the API and save it to a JSON file
def extractData():

    #URL variable for where the data is pulled from
    url = "https://dummyjson.com/products?limit=0"

    #Make a request to get the data from the url
    #Timeout after 10 seconds and throw an exception if the request fails
    try:
        response = requests.get(url, timeout = 10)
    except requests.exceptions.RequestException as e:
        raise Exception(f"Request failed: {e}") from e

    #Check if the response fails
    response.raise_for_status()

    #Convert the JSON into Python data
    data = response.json()

    #Open rawData in write mode and write the JSON data into it
    with open("data/rawData.json", "w") as file:
        json.dump(data, file, indent=2)

    #From the products key in the Python data dictionary, return the list of products
    return data["products"]
