"""
Standalone OneDrive/SharePoint Uploader for AWS Lambda

Lambda-compatible function to upload a pandas DataFrame to SharePoint/OneDrive.
Works with Python 3.14 runtime.

Usage:
    upload_dataframe_to_sharepoint(df, sharepoint_folder_url, filename)
"""

import os
import io
import msal
import requests
import pandas as pd


# ============= CREDENTIALS FROM ENVIRONMENT =============
SHAREPOINT_CLIENT_ID = os.environ.get('SHAREPOINT_CLIENT_ID')
SHAREPOINT_TENANT_ID = os.environ.get('SHAREPOINT_TENANT_ID')
SHAREPOINT_CERT_THUMBPRINT = os.environ.get('SHAREPOINT_CERT_THUMBPRINT')
SHAREPOINT_CERT_PRIVATE_KEY = os.environ.get('SHAREPOINT_CERT_PRIVATE_KEY')
# ========================================================


def upload_dataframe_to_sharepoint(df, sharepoint_folder_url, filename="output.csv", file_format="csv"):
    """
    Upload a pandas DataFrame to SharePoint/OneDrive as CSV or Excel file.

    Args:
        df (pandas.DataFrame): The DataFrame to upload
        sharepoint_folder_url (str): SharePoint folder URL
            Example: "https://razrgroup.sharepoint.com/sites/Razor/Shared Documents/Vendor Portal"
        filename (str): Name of the file to create (should end with .csv or .xlsx)
        file_format (str): Format to upload - "csv" or "excel" (default: "csv")

    Returns:
        dict: {'success': bool, 'message': str}
    """

    try:
        # Step 1: Get SharePoint access token
        print("Acquiring SharePoint access token...")
        authority = f"https://login.microsoftonline.com/{SHAREPOINT_TENANT_ID}"
        scopes = ["https://razrgroup.sharepoint.com/.default"]

        app = msal.ConfidentialClientApplication(
            client_id=SHAREPOINT_CLIENT_ID,
            authority=authority,
            client_credential={
                "thumbprint": SHAREPOINT_CERT_THUMBPRINT,
                "private_key": SHAREPOINT_CERT_PRIVATE_KEY
            }
        )

        result = app.acquire_token_for_client(scopes=scopes)

        if "access_token" not in result:
            return {
                'success': False,
                'message': f"Failed to get access token: {result.get('error')}"
            }

        access_token = result["access_token"]

        # Step 2: Convert DataFrame to desired format
        if file_format.lower() == "csv":
            print(f"Converting DataFrame to CSV ({len(df)} rows)...")
            csv_buffer = io.StringIO()
            df.to_csv(csv_buffer, index=False)
            file_content = csv_buffer.getvalue().encode('utf-8')

            # Ensure filename ends with .csv
            if not filename.endswith('.csv'):
                filename = filename + '.csv'
        else:  # excel
            print(f"Converting DataFrame to Excel ({len(df)} rows)...")
            excel_buffer = io.BytesIO()
            with pd.ExcelWriter(excel_buffer, engine='openpyxl') as excel_writer:
                df.to_excel(excel_writer, index=False)
            excel_buffer.seek(0)
            file_content = excel_buffer.read()

            # Ensure filename ends with .xlsx
            if not filename.endswith('.xlsx'):
                filename = filename + '.xlsx'

        # Step 3: Parse SharePoint URL
        # Expected: https://domain.sharepoint.com/sites/SiteName/Shared Documents/FolderPath
        parts = sharepoint_folder_url.split('/sites/')
        if len(parts) != 2:
            return {
                'success': False,
                'message': "Invalid SharePoint URL format"
            }

        domain = parts[0]
        path_parts = parts[1].split('/', 1)
        site_name = path_parts[0]
        library_path = '/' + path_parts[1] if len(path_parts) > 1 else ''

        site_url = f"{domain}/sites/{site_name}"

        # Step 4: Upload to SharePoint
        print(f"Uploading {filename} to SharePoint...")
        upload_url = f"{site_url}/_api/web/GetFolderByServerRelativeUrl('/sites/{site_name}{library_path}')/Files/add(url='{filename}',overwrite=true)"

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/json;odata=verbose"
        }

        response = requests.post(upload_url, headers=headers, data=file_content)

        if response.status_code == 200:
            return {
                'success': True,
                'message': f"File '{filename}' uploaded successfully to {sharepoint_folder_url}"
            }
        else:
            return {
                'success': False,
                'message': f"Upload failed: {response.status_code} - {response.text}"
            }

    except Exception as e:
        return {
            'success': False,
            'message': f"Error: {str(e)}"
        }


# Example usage (for testing locally)
if __name__ == "__main__":
    # Create a sample DataFrame
    sample_df = pd.DataFrame({
        'Name': ['Alice', 'Bob', 'Charlie'],
        'Age': [25, 30, 35],
        'City': ['New York', 'London', 'Tokyo']
    })

    # Upload to SharePoint
    result = upload_dataframe_to_sharepoint(
        df=sample_df,
        sharepoint_folder_url="https://razrgroup.sharepoint.com/sites/Razor/Shared Documents/Vendor Portal",
        filename="test_upload.xlsx"
    )

    print(result)
