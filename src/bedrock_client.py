import boto3
import json
import os
import time
import random
from botocore.exceptions import ClientError
from dotenv import load_dotenv
import logging

load_dotenv()
logging.basicConfig(level=os.getenv('LOG_LEVEL', 'INFO'))
logger = logging.getLogger(__name__)

class BedrockClient:
    def __init__(self):
        self.region = os.getenv('AWS_REGION', 'us-east-1')
        self.max_retries = int(os.getenv('MAX_RETRIES', 3))
        self.timeout = int(os.getenv('TIMEOUT_SECONDS', 30))

        # Use session for connection pooling (Performance)
        session = boto3.Session(profile_name=os.getenv('AWS_PROFILE'))
        self.client = session.client(
            'bedrock-runtime',
            region_name=self.region,
            config=boto3.session.Config(
                retries={'max_attempts': self.max_retries, 'mode': 'adaptive'},
                connect_timeout=self.timeout,
                read_timeout=self.timeout
            )
        )

    def invoke_model(self, prompt, model_id=None, temperature=0.0, max_tokens=2000):
        if model_id is None:
            model_id = os.getenv('BEDROCK_MODEL_EXTRACTION')

        for attempt in range(self.max_retries):
            try:
                body = json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                    "messages": [{"role": "user", "content": prompt}]
                })

                logger.info(f"Invoking model {model_id} (attempt {attempt + 1})")
                start_time = time.time()

                response = self.client.invoke_model(
                    modelId=model_id,
                    body=body
                )

                elapsed = time.time() - start_time
                logger.info(f"Model invocation completed in {elapsed:.2f}s")

                response_body = json.loads(response['body'].read())
                return response_body['content'][0]['text']


            except ClientError as e:
                error_code = e.response['Error']['Code']
                logger.error(f"Bedrock error: {error_code}")

                # Implement exponential backoff (Reliability)
                if error_code == 'ThrottlingException' and attempt < self.max_retries - 1:
                    wait_time = (2 ** attempt) + (random.randint(0, 1000) / 1000)
                    logger.info(f"Throttled. Retrying in {wait_time:.2f}s")
                    time.sleep(wait_time)
                    continue
                raise
            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}")
                raise

        raise Exception(f"Failed after {self.max_retries} attempts")
