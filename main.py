import sys
import logging
from src.document_processor import DocumentProcessor
from src.cloudwatch_logger import CloudWatchLogger

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    try:
        processor = DocumentProcessor()
        cw_logger = CloudWatchLogger()

        # Process test document
        result = processor.process_document('claims/input/sample_claim_1.txt')

        # Log to CloudWatch
        try:
            print("DEBUG: About to log to CloudWatch...")
            cw_logger.log_processing_event({
                "status": "success",
                "document": "sample_claim_1.txt",
                "metrics": processor.get_metrics()
            })
            print("DEBUG: CloudWatch logging completed successfully")
        except Exception as e:
            print(f"DEBUG: CloudWatch logging failed: {str(e)}")

        print("\n=== PROCESSING COMPLETE ===")
        print(f"\nExtracted Information:\n{result['extracted_info']}")
        print(f"\nSummary:\n{result['summary']}")
        print(f"\nMetrics: {processor.get_metrics()}")

    except Exception as e:
        logger.error(f"Processing failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
