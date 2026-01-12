from src.forest.configuration.mongo_db_connection import MongoDBClient
from src.forest.constant.database import DB_NAME
from src.forest.exception import ForestException
from src.forest.logger import logging
import pandas as pd
import sys
from typing import Optional
import numpy as np

class ForestData:
    def __init__(self):
        try:
            self.mongo_client = MongoDBClient(database_name=DB_NAME)
        except Exception as e:
            raise ForestException(e, sys)

    def export_collection_as_dataframe(
        self, collection_name: Optional[str] = None
    ) -> pd.DataFrame:
        try:
            if collection_name is None:
                raise ForestException("Collection name cannot be None", sys)

            # Connect to collection
            collection = self.mongo_client.database[collection_name]

            # Convert to DataFrame
            df = pd.DataFrame(list(collection.find()))

            if "_id" in df.columns:
                df = df.drop(columns=["_id"], axis=1)

            df.replace({"na": np.nan}, inplace=True)
            return df

        except Exception as e:
            raise ForestException(e, sys)


# just for checking
if __name__ == "__main__":
    try:
        obj = ForestData()
        # Example call (optional): replace with your actual collection
        # df = obj.export_collection_as_dataframe("your_collection_name")

        print("✨ Execution Successful! Your script ran without any issues.")
    except Exception as e:
        print("❌ Execution Failed! An error occurred.")
        print(str(e))
