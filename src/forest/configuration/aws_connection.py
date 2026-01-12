import boto3
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class S3Client:

    s3_client = None
    s3_resource = None

    def __init__(self, region_name=None):

        if region_name is None:
            region_name = os.getenv("AWS_DEFAULT_REGION")

        if S3Client.s3_client is None or S3Client.s3_resource is None:

            access_key = os.getenv("AWS_ACCESS_KEY_ID")
            secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")

            if access_key is None:
                raise Exception("Environment Variable 'AWS_ACCESS_KEY_ID' is not set")

            if secret_key is None:
                raise Exception("Environment Variable 'AWS_SECRET_ACCESS_KEY' is not set")

            # Create S3 Resource
            S3Client.s3_resource = boto3.resource(
                's3',
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key,
                region_name=region_name
            )

            # Create S3 Client
            S3Client.s3_client = boto3.client(
                's3',
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key,
                region_name=region_name
            )

        self.s3_client = S3Client.s3_client
        self.s3_resource = S3Client.s3_resource


# ✅ Execution Check Block
if __name__ == "__main__":
    try:
        s3 = S3Client()
        print("✅ AWSConnection.py executed successfully. S3 Client & Resource initialized.")
    except Exception as e:
        print("❌ AWSConnection.py execution failed.")
        print("Error:", str(e))
