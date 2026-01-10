Insurance Claim Processor - Amazon Bedrock POC

AI-powered insurance claim document processor using Amazon Bedrock, following AWS Well-Architected Framework best practices.

🏗️ Architecture

This solution processes insurance claim documents using:
• Amazon S3: Document storage with versioning and encryption
• Amazon Bedrock: Claude 3.5 Sonnet for information extraction, Claude 3 Haiku for summaries
• AWS CloudWatch: Logging, monitoring, and dashboards
• AWS CloudTrail: Audit logging and compliance
• Flask Web Interface: Modern drag-and-drop UI for document processing

🎯 AWS Well-Architected Framework Alignment

| Pillar | Implementation |
|--------|----------------|
| Operational Excellence | CloudWatch logging, metrics tracking, automated monitoring dashboards |
| Security | IAM least privilege policies, MFA, S3 encryption (SSE-S3), CloudTrail audit logs |
| Reliability | Exponential backoff retry logic, error handling, S3 versioning |
| Performance Efficiency | Model selection optimization, connection pooling, appropriate model sizing |
| Cost Optimization | Right-sized models (Haiku for summaries), 7-day log retention, S3 Intelligent-Tiering ready |
| Sustainability | Efficient model selection, minimal data transfer, optimized processing |

📋 Prerequisites
• AWS Account with Bedrock access
• Python 3.9 or higher
• AWS CLI installed
• Homebrew (for Mac users)
• Basic understanding of AWS services

🚀 Setup Instructions
Clone the Repository
Set Up Python Environment
Configure AWS Credentials
Set Up Environment Variables

Important: Environment Configuration
Copy the example environment file:
Edit .env and replace the placeholder values with your actual AWS configuration:
Never commit your .env file to Git - it contains sensitive credentials!
Create S3 Bucket and Folder Structure
Set Up IAM Permissions

Create an IAM policy with the following permissions (see full policy in docs/iam-policy.json):
• S3: GetObject, PutObject, PutObjectTagging, ListBucket
• Bedrock: InvokeModel (for foundation models and inference profiles)
• CloudWatch Logs: CreateLogGroup, CreateLogStream, PutLogEvents, PutRetentionPolicy
• CloudWatch: DescribeLogGroups, DescribeLogStreams, GetLogEvents
Upload Test Document
Run the Application

Command Line Interface:

Web Interface:

Then open your browser to: localhost:5001

📁 Project Structure

💡 How It Works
Document Upload: Insurance claim documents are uploaded to S3 (claims/input/) or via web interface
Information Extraction: Claude 3.5 Sonnet extracts structured data (claimant name, policy number, incident details)
Summary Generation: Claude 3 Haiku generates a concise 2-3 sentence summary
Results Storage: Processed results saved to S3 (claims/results/) with metadata and tags
Monitoring: All operations logged to CloudWatch for observability

🌐 Web Interface

The project includes a Flask web interface for easy document upload and processing!

Features:
• 📤 Drag-and-drop file upload
• 🎨 Modern, responsive UI with gradient design
• ⚡ Real-time processing feedback with loading animation
• 📊 Visual display of extracted information in grid layout
• 📝 AI-generated summaries
• 📈 Processing metrics dashboard

Running the Web Interface

Then open your browser to: localhost:5001

Supported File Types:
• TXT (plain text)
• PDF (coming soon)
• DOC/DOCX (coming soon)
• Maximum file size: 16MB

📊 Sample Output

Extracted Information:

AI-Generated Summary:
"On December 15, 2025, John Smith was involved in a rear-end collision at the intersection of Main Street and Oak Avenue. His vehicle sustained damage to the rear bumper, tail lights, and trunk when another vehicle failed to stop at a red light. The claim amount is $5,500."

Processing Metrics:
• Processing Time: ~4-5 seconds per document
• Extraction Model: Claude 3.5 Sonnet
• Summary Model: Claude 3 Haiku

💰 Cost Estimate

| Service | Usage | Estimated Cost |
|---------|-------|----------------|
| Amazon Bedrock (Claude 3.5 Sonnet) | ~20 documents | $0.20 |
| Amazon Bedrock (Claude 3 Haiku) | ~20 summaries | $0.02 |
| Amazon S3 | Storage + requests | $0.50/month |
| CloudWatch Logs | 7-day retention | Free tier |
| CloudTrail | Audit logging | Free tier |
| Total | Monthly POC | ~$1-2 |

🔒 Security Features
• ✅ IAM least privilege policies
• ✅ MFA enabled for IAM users
• ✅ S3 server-side encryption (SSE-S3)
• ✅ S3 bucket versioning enabled
• ✅ SSL/TLS enforced for all S3 operations
• ✅ CloudTrail audit logging
• ✅ No hardcoded credentials (uses AWS profiles and environment variables)
• ✅ Sensitive files excluded from version control

📈 Monitoring & Observability
• CloudWatch Dashboard: BedrockPOC-Monitoring for real-time metrics
• CloudWatch Logs: /aws/bedrock-poc/processing with 7-day retention
• Metrics Tracked: Processing time, document count, error rate, model performance
• S3 Tags: Cost allocation tags for tracking expenses by project and environment

🧪 Testing

Test with sample document:

Test web interface:
Run python app.py
Open localhost:5001
Upload testdata/sampleclaim_1.txt
Verify extraction and summary generation

Expected processing time: ~4-5 seconds per document

🛠️ Troubleshooting

Issue: AccessDeniedException when invoking Bedrock
• Solution: Ensure IAM policy includes bedrock:InvokeModel for both foundation models and inference profiles (ARN format: arn:aws:bedrock:::inference-profile/*)

Issue: No logs appearing in CloudWatch
• Solution: Verify IAM policy includes logs:PutLogEvents, logs:CreateLogStream, and logs:PutRetentionPolicy

Issue: S3 upload fails with AccessDenied
• Solution: Check IAM policy includes s3:PutObject and s3:PutObjectTagging for your bucket

Issue: Flask returns 403 error
• Solution: Port 5000 may be in use (AirPlay on Mac). Change to port 5001 in app.py

Issue: Template not found error in Flask
• Solution: Ensure templates/index.html exists in the correct location (templates folder must be at project root level)

🚀 Future Enhancements
• [ ] PDF and DOCX document parsing
• [ ] Batch processing for multiple documents
• [ ] Amazon Bedrock Knowledge Base integration for RAG
• [ ] Content filtering with Bedrock Guardrails
• [ ] Email notifications via Amazon SNS
• [ ] Lambda function for event-driven processing
• [ ] Result export to CSV/Excel
• [ ] User authentication and multi-tenancy
• [ ] Advanced analytics dashboard

📚 Resources
• docs.aws.amazon.com/bedrock/
• aws.amazon.com/architecture/well-architected/
• docs.anthropic.com/claude/docs
• flask.palletsprojects.com/

📝 License

MIT License - See LICENSE file for details

👤 Author

Built as part of AWS GenAI learning journey. This project demonstrates hands-on experience with:
• Amazon Bedrock and foundation models
• AWS Well-Architected Framework principles
• IAM security best practices
• CloudWatch monitoring and observability
• Python development with AWS SDK (boto3)
• Full-stack development with Flask

Connect with me on linkedin.com/in/YOUR-PROFILE for AWS and GenAI discussions!

🏷️ Tags

#AWS #AmazonBedrock #GenAI #Claude #Python #Flask #CloudComputing #WellArchitected #awsexamprep #MachineLearning #AI

🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

📧 Support

If you have questions or run into issues:
Check the Troubleshooting section above
Review AWS documentation links
Open an issue on GitHub
Connect on LinkedIn for discussions

⭐ If you found this project helpful, please star the repository and share it with the AWS community!

Built with ❤️ using Amazon Bedrock and Claude AI