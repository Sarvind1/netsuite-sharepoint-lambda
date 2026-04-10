import os
import json
import base64
import requests


def call_lambda(search_id, search_type, sharepoint_url, filename=None, column_mapping=None):
    """
    Call the deployed AWS Lambda function URL to fetch NetSuite data and upload to SharePoint.

    Args:
        search_id (str): NetSuite saved search ID
        search_type (str): Type of search (e.g., "transaction", "vendor", etc.)
        sharepoint_url (str): SharePoint folder URL for upload
        filename (str, optional): Filename for SharePoint upload
        column_mapping (dict, optional): Column mapping dictionary

    Returns:
        dict: Response from Lambda function
    """
    # Lambda URL
    lambda_url = os.environ.get('LAMBDA_FUNCTION_URL')

    # Prepare payload
    payload = {
        "search_id": search_id,
        "search_type": search_type,
        "sharepoint_url": sharepoint_url
    }

    if filename:
        payload["filename"] = filename

    if column_mapping:
        payload["column_mapping"] = column_mapping

    print(f"Calling Lambda with search_id={search_id}, search_type={search_type}")
    print(f"SharePoint URL: {sharepoint_url}")
    print(f"Filename: {filename or f'search_{search_id}.csv'}")
    print(f"Payload size: {len(json.dumps(payload))} bytes")

    try:
        # Make POST request to Lambda
        response = requests.post(
            lambda_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=120  # 2 minute timeout
        )

        print(f"Response status code: {response.status_code}")

        # Parse response
        result = response.json()

        if response.status_code == 200:
            # Success - file uploaded to SharePoint
            body = json.loads(result) if isinstance(result, str) else result
            print(f"✓ SUCCESS: {body.get('message', 'File uploaded to SharePoint')}")
            print(f"  Filename: {body.get('filename')}")
            print(f"  Rows: {body.get('rows')}")

            # Save CSV locally if returned
            if 'csv_base64' in body:
                csv_content = base64.b64decode(body['csv_base64']).decode('utf-8')
                local_filename = f"search_{search_id}_downloaded.csv"
                with open(local_filename, 'w', encoding='utf-8') as f:
                    f.write(csv_content)
                print(f"  CSV saved locally: {local_filename}")

                # Show preview
                lines = csv_content.split("\n")
                print(f"\n  Preview (first 3 lines):")
                for i, line in enumerate(lines[:3], 1):
                    print(f"    {i}: {line[:100]}{'...' if len(line) > 100 else ''}")

            return {
                "success": True,
                "result": body
            }
        else:
            # Error response
            error_message = result.get("body", result)
            if isinstance(error_message, str):
                try:
                    error_message = json.loads(error_message)
                except:
                    pass

            print(f"✗ Error: {error_message}")
            return {
                "success": False,
                "error": error_message,
                "status_code": response.status_code
            }

    except requests.exceptions.Timeout:
        print("✗ Request timed out after 120 seconds")
        return {"success": False, "error": "Request timeout"}

    except requests.exceptions.RequestException as e:
        print(f"✗ Request failed: {str(e)}")
        return {"success": False, "error": str(e)}

    except Exception as e:
        print(f"✗ Unexpected error: {str(e)}")
        return {"success": False, "error": str(e)}


if __name__ == "__main__":
    # Load column mapping from JSON file
    try:
        with open("column_mapping.json", "r") as f:
            column_mapping = json.load(f)
        print(f"Loaded column mapping with {len(column_mapping)} columns\n")
    except FileNotFoundError:
        print("Warning: column_mapping.json not found, proceeding without column mapping\n")
        column_mapping = None

    # SharePoint configuration
    sharepoint_url = "https://razrgroup.sharepoint.com/sites/Razor/Shared Documents/Vendor Portal"

    # Test: Fetch NetSuite data and upload to SharePoint
    print("=" * 60)
    print("NetSuite → SharePoint Integration Test")
    print("=" * 60)
    result = call_lambda(
        search_id="115805",
        search_type="transaction",
        sharepoint_url=sharepoint_url,
        filename="lambda_test_upload.csv",
        column_mapping=column_mapping
    )
