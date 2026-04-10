"""
Test script for onedrive_uploader.py

This script tests the upload_dataframe_to_sharepoint function with sample data.
"""

import pandas as pd
from onedrive_uploader import upload_dataframe_to_sharepoint


def test_upload():
    """Test uploading a sample DataFrame to SharePoint."""

    print("=" * 60)
    print("Testing OneDrive/SharePoint Uploader")
    print("=" * 60)

    # Create a sample DataFrame
    print("\n1. Creating sample DataFrame...")
    sample_df = pd.DataFrame({
        'Name': ['Alice', 'Bob', 'Charlie', 'Diana', 'Eve'],
        'Age': [25, 30, 35, 28, 32],
        'City': ['New York', 'London', 'Tokyo', 'Paris', 'Berlin'],
        'Department': ['Engineering', 'Sales', 'Marketing', 'HR', 'Engineering'],
        'Salary': [75000, 65000, 70000, 60000, 80000]
    })

    print(f"   ✓ Created DataFrame with {len(sample_df)} rows and {len(sample_df.columns)} columns")
    print("\nSample data:")
    print(sample_df.to_string(index=False))

    # SharePoint folder URL
    sharepoint_folder_url = "https://razrgroup.sharepoint.com/sites/Razor/Shared Documents/Vendor Portal"
    filename = "test_upload_sample.csv"

    print(f"\n2. Uploading to SharePoint as CSV...")
    print(f"   Destination: {sharepoint_folder_url}")
    print(f"   Filename: {filename}")

    # Upload as CSV
    result = upload_dataframe_to_sharepoint(
        df=sample_df,
        sharepoint_folder_url=sharepoint_folder_url,
        filename=filename,
        file_format="csv"
    )

    # Display result
    print(f"\n3. Upload Result:")
    print("-" * 60)
    if result['success']:
        print(f"   ✓ SUCCESS")
        print(f"   {result['message']}")
    else:
        print(f"   ✗ FAILED")
        print(f"   {result['message']}")
    print("-" * 60)

    return result


if __name__ == "__main__":
    result = test_upload()

    # Exit with appropriate code
    exit(0 if result['success'] else 1)
