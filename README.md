# NetSuite to SharePoint Lambda Integration

Automated AWS Lambda-based integration that fetches NetSuite saved search data and uploads it to Microsoft SharePoint/OneDrive. Designed for serverless execution with no local server requirements.

## Features

- **NetSuite Data Extraction**: Fetch data from NetSuite saved searches using OAuth1 authentication
- **Column Mapping**: Optional field name mapping for data transformation
- **SharePoint Upload**: Direct upload of results to SharePoint/OneDrive as CSV or Excel files
- **AWS Lambda Ready**: Optimized for Python 3.14 Lambda runtime with minimal dependencies
- **CSV Base64 Response**: Option to return CSV data as base64-encoded content in Lambda responses
- **Automatic Formatting**: Convert NetSuite JSON responses to flattened pandas DataFrames
- **Rate Limiting Handling**: Built-in retry logic for NetSuite API rate limits

## Tech Stack

- **Python 3.14+**
- **AWS Lambda** - Serverless compute
- **Authlib** - OAuth1 authentication for NetSuite
- **Pandas** - Data manipulation and CSV generation
- **MSAL** - Microsoft authentication for SharePoint
- **Requests** - HTTP client for API calls

## Setup Instructions

### Prerequisites

- AWS Lambda function deployed or ready to deploy
- NetSuite instance with API credentials
- Microsoft 365 tenant with SharePoint access
- Python 3.14 or higher

### 1. Clone and Install Dependencies

```bash
git clone <repository-url>
cd ss-pull-lambda

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements_sharepoint.txt
```

### 2. Configure Environment Variables

Copy the example environment file and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env` with your actual credentials:

**NetSuite API Credentials:**
- `NETSUITE_CONSUMER_KEY` - OAuth consumer key from NetSuite
- `NETSUITE_CONSUMER_SECRET` - OAuth consumer secret
- `NETSUITE_TOKEN_ID` - Token ID for user
- `NETSUITE_TOKEN_SECRET` - Token secret for user
- `NETSUITE_ACCOUNT_ID` - NetSuite account ID (e.g., 6979138)

**SharePoint/Microsoft 365 Credentials:**
- `SHAREPOINT_CLIENT_ID` - Azure AD app registration client ID
- `SHAREPOINT_TENANT_ID` - Azure AD tenant ID
- `SHAREPOINT_CERT_THUMBPRINT` - Certificate thumbprint for app authentication
- `SHAREPOINT_CERT_PRIVATE_KEY` - Private key in PEM format

**AWS Lambda:**
- `LAMBDA_FUNCTION_URL` - Deployed Lambda function URL

### 3. Load Environment Variables

```bash
# For local testing
source .env

# For AWS Lambda, set these in Lambda environment variables section
```

## Usage

### Lambda Integration (Recommended)

Invoke the Lambda function with a JSON payload:

```python
from call_lambda import call_lambda

result = call_lambda(
    search_id="115805",
    search_type="transaction",
    sharepoint_url="https://razrgroup.sharepoint.com/sites/Razor/Shared Documents/Vendor Portal",
    filename="report.csv",
    column_mapping={"id": "result_id", "date_created": "datecreated"}
)

if result['success']:
    print(f"✓ SUCCESS: File uploaded to SharePoint")
else:
    print(f"✗ ERROR: {result['error']}")
```

### Direct Python Usage

```python
from pull_ss import main as fetch_netsuite_data
from onedrive_uploader import upload_dataframe_to_sharepoint

# Fetch data from NetSuite
df = fetch_netsuite_data(search_id="115805", search_type="transaction")

# Upload to SharePoint
result = upload_dataframe_to_sharepoint(
    df=df,
    sharepoint_folder_url="https://razrgroup.sharepoint.com/sites/Razor/Shared Documents/Vendor Portal",
    filename="export.csv"
)
```

### AWS Lambda Handler

The Lambda handler expects JSON with the following structure:

```json
{
    "search_id": "115805",
    "search_type": "transaction",
    "sharepoint_url": "https://razrgroup.sharepoint.com/sites/Razor/Shared Documents/Vendor Portal",
    "filename": "report.csv",
    "column_mapping": {
        "id": "result_id",
        "date_created": "datecreated"
    }
}
```

Response:

```json
{
    "statusCode": 200,
    "body": {
        "success": true,
        "message": "File uploaded to SharePoint",
        "filename": "report.csv",
        "rows": 1234
    }
}
```

## Project Structure

- `pull_ss.py` - NetSuite API client and data fetching
- `onedrive_uploader.py` - SharePoint/OneDrive upload functionality
- `lambda_handler.py` - AWS Lambda entry point
- `call_lambda.py` - Client for invoking Lambda function
- `column_mapping.json` - Optional field mapping configuration
- `requirements.txt` - Core Python dependencies
- `requirements_sharepoint.txt` - SharePoint/Microsoft specific dependencies
- `.env.example` - Environment variable template
- `.gitignore` - Git exclusion rules

## Testing

Run the test uploader with sample data:

```bash
python test_uploader.py
```

Test the Lambda integration:

```bash
python call_lambda.py
```

## Security Notes

- **Never commit `.env` files** - they contain secrets
- Store credentials in AWS Secrets Manager for production deployments
- NetSuite credentials use OAuth1-HMAC-SHA256 signing
- SharePoint uses certificate-based authentication (mutual TLS)
- Lambda function URL should be restricted to authorized principals only

## Troubleshooting

**Rate Limit Errors (429)**: The client automatically retries after 10 seconds. Check your NetSuite API quota.

**Authentication Failures**: Verify that:
- NetSuite OAuth credentials are valid and enabled
- Token is not revoked or expired
- Account ID matches the token's assigned account
- SharePoint certificate is valid and matches the thumbprint

**SharePoint Upload Failures**: Ensure:
- SharePoint URL is correctly formatted with `/sites/` path
- User/app has write permissions to the target folder
- Certificate-based auth is configured in Azure AD

## License

[Specify your license]

## Contributing

[Contribution guidelines if applicable]
