import boto3
import json
import os
import logging
from datetime import datetime
from src.bedrock_client import BedrockClient
from src.prompt_manager import PromptTemplateManager

logger = logging.getLogger(__name__)

class DocumentProcessor:
    def __init__(self):
        session = boto3.Session(profile_name=os.getenv('AWS_PROFILE'))
        self.s3_client = session.client('s3')
        self.bedrock_client = BedrockClient()
        self.prompt_manager = PromptTemplateManager()
        self.bucket_name = os.getenv('S3_BUCKET_NAME')

        # Metrics for monitoring (Operational Excellence)
        self.metrics = {
            "documents_processed": 0,
            "total_processing_time": 0,
            "errors": 0
        }

    def process_document(self, s3_key):
        start_time = datetime.utcnow()

        try:
            logger.info(f"Processing document: {s3_key}")

            # Step 1: Get document from S3 with error handling
            try:
                response = self.s3_client.get_object(Bucket=self.bucket_name, Key=s3_key)
                document_text = response['Body'].read().decode('utf-8')
            except Exception as e:
                logger.error(f"S3 read error: {str(e)}")
                raise

            # Step 2: Extract information using recommended model
            extract_prompt = self.prompt_manager.get_prompt('extract_info', document_text=document_text)
            extraction_model = os.getenv('BEDROCK_MODEL_EXTRACTION')
            extracted_info = self.bedrock_client.invoke_model(
                extract_prompt,
                model_id=extraction_model,
                temperature=0.0
            )

            # Step 3: Generate summary using cost-optimized model
            summary_prompt = self.prompt_manager.get_prompt('generate_summary', extracted_info=extracted_info)
            summary_model = os.getenv('BEDROCK_MODEL_SUMMARY')
            summary = self.bedrock_client.invoke_model(
                summary_prompt,
                model_id=summary_model,
                temperature=0.7,
                max_tokens=500
            )

            # Step 4: Save results with metadata
            processing_time = (datetime.utcnow() - start_time).total_seconds()
            result = {
                "document": s3_key,
                "extracted_info": extracted_info,
                "summary": summary,
                "metadata": {
                    "processed_at": datetime.utcnow().isoformat(),
                    "processing_time_seconds": processing_time,
                    "extraction_model": extraction_model,
                    "summary_model": summary_model
                }
            }

            # Save to S3 with tags
            result_key = s3_key.replace('input', 'results').replace('.txt', '_result.json')
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=result_key,
                Body=json.dumps(result, indent=2),
                ContentType='application/json',
                Tagging='Project=BedrockPOC&Status=Processed'
            )

            # Update metrics
            self.metrics["documents_processed"] += 1
            self.metrics["total_processing_time"] += processing_time

            logger.info(f"Successfully processed {s3_key} in {processing_time:.2f}s")
            return result

        except Exception as e:
            self.metrics["errors"] += 1
            logger.error(f"Processing failed for {s3_key}: {str(e)}")
            raise

    def get_metrics(self):
        """Return processing metrics (Operational Excellence)"""
        if self.metrics["documents_processed"] > 0:
            self.metrics["avg_processing_time"] = (
                self.metrics["total_processing_time"] /
                self.metrics["documents_processed"]
            )
        return self.metrics
