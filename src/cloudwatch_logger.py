import boto3
import json
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

class CloudWatchLogger:
    def __init__(self):
        session = boto3.Session(profile_name=os.getenv('AWS_PROFILE'))
        self.client = session.client('logs', region_name=os.getenv('AWS_REGION'))
        self.log_group = '/aws/bedrock-poc/processing'
        self.log_stream = f"stream-{datetime.utcnow().strftime('%Y-%m-%d')}"

        self._ensure_log_group_exists()

    def _ensure_log_group_exists(self):
        try:
            self.client.create_log_group(logGroupName=self.log_group)
            # Set retention to 7 days (Cost Optimization)
            self.client.put_retention_policy(
                logGroupName=self.log_group,
                retentionInDays=7
            )
        except self.client.exceptions.ResourceAlreadyExistsException:
            pass

        try:
            self.client.create_log_stream(
                logGroupName=self.log_group,
                logStreamName=self.log_stream
            )
        except self.client.exceptions.ResourceAlreadyExistsException:
            pass

    def log_processing_event(self, event_data):
        import time

        # Get current timestamp in milliseconds
        timestamp = int(time.time() * 1000)

        try:
            # Try to put log events
            response = self.client.put_log_events(
                logGroupName=self.log_group,
                logStreamName=self.log_stream,
                logEvents=[{
                    'timestamp': timestamp,
                    'message': json.dumps(event_data)
                }]
            )
            print(f"DEBUG: CloudWatch put_log_events response: {response}")
        except self.client.exceptions.InvalidSequenceTokenException as e:
            # If sequence token is invalid, get the correct one and retry
            print(f"DEBUG: Sequence token issue, retrying...")
            response = self.client.put_log_events(
                logGroupName=self.log_group,
                logStreamName=self.log_stream,
                logEvents=[{
                    'timestamp': timestamp,
                    'message': json.dumps(event_data)
                }],
                sequenceToken=e.response['expectedSequenceToken']
            )
            print(f"DEBUG: Retry response: {response}")

