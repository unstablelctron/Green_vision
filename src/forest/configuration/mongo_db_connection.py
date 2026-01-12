import sys
import os
import pymongo
import certifi
from dotenv import load_dotenv
# pip install -e .
from src.forest.exception import ForestException
from src.forest.constant.database import DB_NAME, COLLECTION_NAME

load_dotenv()

ca = certifi.where()

class MongoDBClient:
    client = None
    def __init__(self,database_name=DB_NAME) -> None:
        try:
            if MongoDBClient.client is None:
                mongo_db_url = "mongodb+srv://Anand:11223344@cluster0.9wnjbeg.mongodb.net/"
                if mongo_db_url is None:
                    raise Exception("MongoDB URL is not set in environment variables")
                MongoDBClient.client = pymongo.MongoClient(mongo_db_url, tlsCAFile=ca)
                self.client = MongoDBClient.client
                self.database = self.client[database_name]
                self.database_name = database_name
                print(f"Connected to MongoDB database: {database_name}")
        except Exception as e:
            raise ForestException(e, sys) from e
if __name__ == "__main__":
    client = MongoDBClient()
        