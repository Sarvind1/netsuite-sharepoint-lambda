import json
import csv
import io
from pull_ss import main as fetch_netsuite_df
from onedrive_uploader import upload_dataframe_to_sharepoint


def lambda_handler(event, context):
    """
    AWS Lambda handler to fetch NetSuite saved search and upload to SharePoint.

    Expected event structure:
    {
        "search_id": "112379",
        "search_type": "transaction",
        "column_mapping": {  # optional
            "id": "result_id",
            "date_created": "datecreated",
            ...
        },
        "sharepoint_url": "https://razrgroup.sharepoint.com/sites/Razor/Shared Documents/Vendor Portal",
        "filename": "report.csv"  # optional, defaults to search_{search_id}.csv
    }

    Returns:
    {
        "statusCode": 200,
        "body": {
            "success": true,
            "message": "File uploaded to SharePoint",
            "filename": "report.csv",
            "rows": 1234
        }
    }
    """
    try:
        # Parse input - handle Lambda Function URL format
        if "body" in event and isinstance(event["body"], str):
            # Lambda Function URL wraps the JSON payload in event["body"]
            body = json.loads(event["body"])
        else:
            # Direct Lambda invocation or already parsed
            body = event

        search_id = body.get("search_id")
        search_type = body.get("search_type")
        column_mapping = body.get("column_mapping")
        sharepoint_url = body.get("sharepoint_url")
        filename = body.get("filename", f"search_{search_id}.csv")

        if not search_id or not search_type:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Missing required parameters: search_id and search_type"})
            }

        if not sharepoint_url:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Missing required parameter: sharepoint_url"})
            }

        # Fetch data from NetSuite
        df = fetch_netsuite_df(search_id, search_type)

        if df.empty:
            return {
                "statusCode": 404,
                "body": json.dumps({"error": "No data returned from NetSuite search"})
            }

        # Apply column mapping if provided
        if column_mapping:
            # Create reverse mapping: CSV column name (value) -> desired name (key)
            reverse_mapping = {v: k for k, v in column_mapping.items()}

            print(f"DEBUG: Original columns: {list(df.columns)[:10]}...")  # Show first 10
            print(f"DEBUG: Reverse mapping sample: {list(reverse_mapping.items())[:5]}...")

            # Rename columns that exist in the DataFrame
            df = df.rename(columns=reverse_mapping)

            print(f"DEBUG: Renamed columns: {list(df.columns)[:10]}...")

            # Only keep columns that are in the column_mapping (in the specified order)
            ordered_columns = [col for col in column_mapping.keys() if col in df.columns]

            print(f"DEBUG: Ordered columns to keep: {ordered_columns[:10]}...")
            print(f"DEBUG: Total columns kept: {len(ordered_columns)} out of {len(column_mapping)} in mapping")

            df = df[ordered_columns]

        # Replace True/False with Yes/No across all columns
        df = df.replace({True: "Yes", False: "No"})

        print(f"Prepared DataFrame with {len(df)} rows for upload")

        # Convert DataFrame to CSV
        csv_buffer = io.StringIO()
        df.to_csv(csv_buffer, index=False, encoding="utf-8")
        csv_content = csv_buffer.getvalue()

        # Upload to SharePoint
        upload_result = upload_dataframe_to_sharepoint(
            df=df,
            sharepoint_folder_url=sharepoint_url,
            filename=filename,
            file_format="csv"
        )

        # Base64 encode CSV for response
        csv_base64 = csv_content.encode("utf-8")
        import base64
        csv_base64_encoded = base64.b64encode(csv_base64).decode("utf-8")

        if upload_result['success']:
            return {
                "statusCode": 200,
                "headers": {
                    "Content-Type": "application/json"
                },
                "body": json.dumps({
                    "success": True,
                    "message": upload_result['message'],
                    "filename": filename,
                    "rows": len(df),
                    "csv_base64": csv_base64_encoded
                })
            }
        else:
            return {
                "statusCode": 500,
                "body": json.dumps({
                    "success": False,
                    "error": upload_result['message']
                })
            }

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }


# For local testing
if __name__ == "__main__":
    # Load column mapping from JSON file
    with open("column_mapping.json", "r") as f:
        column_mapping = json.load(f)

    # Test event
    test_event = {
        "search_id": "115805",
        "search_type": "transaction",
        "column_mapping": column_mapping
    }

    result = lambda_handler(test_event, None)

    # Decode and print first few lines to verify
    if result["statusCode"] == 200:
        decoded_csv = base64.b64decode(result["body"]).decode("utf-8")
        lines = decoded_csv.split("\n")[:5]
        print("First 5 lines of CSV:")
        for line in lines:
            print(line)
    else:
        print("Error:", result["body"])

