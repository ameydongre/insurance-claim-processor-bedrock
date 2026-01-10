
import os
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
from src.document_processor import DocumentProcessor
from src.cloudwatch_logger import CloudWatchLogger
import json
from datetime import datetime

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['ALLOWED_EXTENSIONS'] = {'txt', 'pdf', 'doc', 'docx'}

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Allowed: txt, pdf, doc, docx'}), 400
    
    try:
        # Save file locally
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        # Upload to S3
        import boto3
        from dotenv import load_dotenv
        load_dotenv()
        
        session = boto3.Session(profile_name=os.getenv('AWS_PROFILE'))
        s3_client = session.client('s3')
        bucket_name = os.getenv('S3_BUCKET_NAME')
        s3_key = f"claims/input/{unique_filename}"
        
        s3_client.upload_file(
            filepath,
            bucket_name,
            s3_key,
            ExtraArgs={'Tagging': 'Project=BedrockPOC&Environment=Development&Status=New'}
        )
        
        # Process document
        processor = DocumentProcessor()
        cw_logger = CloudWatchLogger()
        
        result = processor.process_document(s3_key)
        
        # Log to CloudWatch
        cw_logger.log_processing_event({
            "status": "success",
            "document": unique_filename,
            "metrics": processor.get_metrics()
        })
        
        # Clean up local file
        os.remove(filepath)
        
        return jsonify({
            'success': True,
            'filename': unique_filename,
            'extracted_info': json.loads(result['extracted_info']) if isinstance(result['extracted_info'], str) else result['extracted_info'],
            'summary': result['summary'],
            'processing_time': result['metadata']['processing_time_seconds']
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/history')
def get_history():
    try:
        import boto3
        from dotenv import load_dotenv
        load_dotenv()
        
        session = boto3.Session(profile_name=os.getenv('AWS_PROFILE'))
        s3_client = session.client('s3')
        bucket_name = os.getenv('S3_BUCKET_NAME')
        
        # List processed results
        response = s3_client.list_objects_v2(
            Bucket=bucket_name,
            Prefix='claims/results/'
        )
        
        results = []
        if 'Contents' in response:
            for obj in response['Contents'][:10]:  # Last 10 results
                key = obj['Key']
                if key.endswith('.json'):
                    result_obj = s3_client.get_object(Bucket=bucket_name, Key=key)
                    result_data = json.loads(result_obj['Body'].read().decode('utf-8'))
                    results.append({
                        'filename': result_data.get('document', '').split('/')[-1],
                        'processed_at': result_data.get('metadata', {}).get('processed_at', ''),
                        'processing_time': result_data.get('metadata', {}).get('processing_time_seconds', 0)
                    })
        
        return jsonify({'results': results})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)

