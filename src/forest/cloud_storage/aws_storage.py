import boto3
from src.forest.configuration.aws_connection import S3Client
from io import StringIO
from typing import Union, List
import os, sys
from src.forest.logger import logging
from mypy_boto3_s3.service_resource import Bucket
from src.forest.exception import ForestException
from botocore.exceptions import ClientError
from pandas import DataFrame, read_csv
import pickle


class SimpleStorageService:

    def __init__(self):
        try:
            s3_client = S3Client()
            self.s3_resource = s3_client.s3_resource
            self.s3_client = s3_client.s3_client
        except Exception as e:
            raise ForestException(e, sys) from e

    def s3_key_path_available(self, bucket_name: str, s3_key: str) -> bool:
        try:
            bucket = self.get_bucket(bucket_name)
            file_objects = list(bucket.objects.filter(Prefix=s3_key))
            return len(file_objects) > 0
        except Exception as e:
            raise ForestException(e, sys) from e

    @staticmethod
    def read_object(object_name: object, decode: bool = True, make_readable: bool = False) -> Union[StringIO, str]:

        logging.info("Entered the read_object method of S3Operations class")

        try:
            if object_name is None:
                raise ForestException("Object is None. Cannot read from None object.", sys)

            if isinstance(object_name, list):
                if len(object_name) > 0:
                    object_name = object_name[0]
                else:
                    raise ForestException("Empty list of objects provided", sys)

            if not hasattr(object_name, 'get'):
                raise ForestException(f"Object of type {type(object_name)} does not have 'get' method", sys)

            response = object_name.get()
            if not response or 'Body' not in response:
                raise ForestException("Invalid response from S3 object get()", sys)

            body = response["Body"]
            content = body.read()

            if decode:
                content = content.decode()

            if make_readable:
                content = StringIO(content)

            logging.info("Exited the read_object method of S3Operations class")
            return content

        except Exception as e:
            logging.error(f"Error in read_object: {str(e)}")
            raise ForestException(e, sys) from e

    def get_bucket(self, bucket_name: str) -> Bucket:
        logging.info("Entered the get_bucket method")

        try:
            bucket = self.s3_resource.Bucket(bucket_name)
            logging.info("Exited the get_bucket method")
            return bucket
        except Exception as e:
            raise ForestException(e, sys) from e

    def get_file_object(self, filename: str, bucket_name: str) -> Union[List[object], object]:

        logging.info(f"Entered get_file_object: {filename} in {bucket_name}")

        try:
            bucket = self.get_bucket(bucket_name)
            file_objects = list(bucket.objects.filter(Prefix=filename))

            if len(file_objects) == 0:
                raise ForestException(f"No object found: {filename}", sys)

            logging.info("Exited get_file_object")
            return file_objects[0] if len(file_objects) == 1 else file_objects

        except Exception as e:
            raise ForestException(e, sys) from e

    def load_model(self, model_name: str, bucket_name: str, model_dir: str = None) -> object:

        logging.info("Entered load_model")

        try:
            model_file = model_name if model_dir is None else model_dir + "/" + model_name
            file_object = self.get_file_object(model_file, bucket_name)
            model_obj = self.read_object(file_object, decode=False)
            model = pickle.loads(model_obj)

            logging.info("Exited load_model")
            return model

        except Exception as e:
            raise ForestException(e, sys) from e

    def create_folder(self, folder_name: str, bucket_name: str) -> None:

        logging.info("Entered create_folder")

        try:
            self.s3_resource.Object(bucket_name, folder_name).load()

        except ClientError as e:
            if e.response["Error"]["Code"] == "404":
                folder_obj = folder_name.rstrip("/") + "/"
                self.s3_client.put_object(Bucket=bucket_name, Key=folder_obj)
            else:
                raise ForestException(e, sys) from e

        logging.info("Exited create_folder")

    def upload_file(self, from_filename: str, to_filename: str, bucket_name: str, remove: bool = True):

        logging.info("Entered upload_file")

        try:
            self.s3_resource.meta.client.upload_file(
                from_filename, bucket_name, to_filename
            )

            if remove:
                os.remove(from_filename)

            logging.info("Exited upload_file")

        except Exception as e:
            raise ForestException(e, sys) from e

    def upload_df_as_csv(self, data_frame: DataFrame, local_filename: str,
                         bucket_filename: str, bucket_name: str) -> None:

        logging.info("Entered upload_df_as_csv")

        try:
            data_frame.to_csv(local_filename, index=False, header=True)
            self.upload_file(local_filename, bucket_filename, bucket_name)
            logging.info("Exited upload_df_as_csv")

        except Exception as e:
            raise ForestException(e, sys) from e

    def get_df_from_object(self, object_: object) -> DataFrame:

        logging.info("Entered get_df_from_object")

        try:
            content = self.read_object(object_, make_readable=True)
            df = read_csv(content, na_values="na")

            logging.info("Exited get_df_from_object")
            return df

        except Exception as e:
            raise ForestException(e, sys) from e

    def read_csv(self, filename: str, bucket_name: str) -> DataFrame:

        logging.info("Entered read_csv")

        try:
            csv_obj = self.get_file_object(filename, bucket_name)
            df = self.get_df_from_object(csv_obj)

            logging.info("Exited read_csv")
            return df

        except Exception as e:
            raise ForestException(e, sys) from e


# ✅ ✅ ✅ EXECUTION CHECKING BLOCK ✅ ✅ ✅
if __name__ == "__main__":
    try:
        s3_service = SimpleStorageService()
        print("✅ simple_storage_service.py executed successfully.")
        print("✅ S3 Client & Resource connected properly.")
    except Exception as error:
        print("❌ simple_storage_service.py execution FAILED.")
        print("❌ Error:", str(error))
