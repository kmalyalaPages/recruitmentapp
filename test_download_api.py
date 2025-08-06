import requests
import os

def test_download_endpoints():
    base_url = "http://127.0.0.1:8000"
    
    print("=== TESTING DOWNLOAD ENDPOINTS ===")
    
    # Test 1: Direct file download by filename
    print("\n1. Testing direct file download:")
    files_in_uploads = os.listdir("uploads")
    if files_in_uploads:
        test_filename = files_in_uploads[0]
        print(f"Testing with file: {test_filename}")
        
        url = f"{base_url}/candidates/test-download/{test_filename}"
        print(f"URL: {url}")
        
        try:
            response = requests.get(url)
            print(f"Status: {response.status_code}")
            print(f"Headers: {dict(response.headers)}")
            print(f"Content length: {len(response.content)} bytes")
            
            # Save the downloaded file
            test_download_path = f"test_downloaded_{test_filename}"
            with open(test_download_path, 'wb') as f:
                f.write(response.content)
            print(f"Downloaded file saved as: {test_download_path}")
            
            # Compare file sizes
            original_size = os.path.getsize(os.path.join("uploads", test_filename))
            downloaded_size = os.path.getsize(test_download_path)
            print(f"Original size: {original_size} bytes")
            print(f"Downloaded size: {downloaded_size} bytes")
            
            if original_size == downloaded_size:
                print("✓ File sizes match!")
            else:
                print("✗ File sizes don't match!")
                
            # Check first few bytes
            with open(os.path.join("uploads", test_filename), 'rb') as f:
                original_bytes = f.read(16)
            with open(test_download_path, 'rb') as f:
                downloaded_bytes = f.read(16)
                
            print(f"Original first 16 bytes: {original_bytes.hex()}")
            print(f"Downloaded first 16 bytes: {downloaded_bytes.hex()}")
            
            if original_bytes == downloaded_bytes:
                print("✓ File headers match!")
            else:
                print("✗ File headers don't match!")
                
        except Exception as e:
            print(f"Error testing direct download: {str(e)}")
    
    # Test 2: Get candidate IDs for resume download test
    print("\n2. Testing candidate resume download:")
    try:
        # Get list of candidates
        response = requests.get(f"{base_url}/candidates/all")
        if response.status_code == 200:
            candidates = response.json()
            if candidates:
                candidate_id = candidates[0].get('_id')
                print(f"Testing with candidate ID: {candidate_id}")
                
                # Test the main resume download endpoint
                url = f"{base_url}/candidates/{candidate_id}/resume"
                print(f"URL: {url}")
                
                response = requests.get(url)
                print(f"Status: {response.status_code}")
                print(f"Headers: {dict(response.headers)}")
                print(f"Content length: {len(response.content)} bytes")
                
                if response.status_code == 200:
                    # Save the downloaded resume
                    candidate_name = candidates[0].get('name', 'unknown').replace(' ', '_')
                    test_resume_path = f"test_resume_{candidate_name}_{candidate_id[:8]}.file"
                    with open(test_resume_path, 'wb') as f:
                        f.write(response.content)
                    print(f"Resume saved as: {test_resume_path}")
            else:
                print("No candidates found")
        else:
            print(f"Failed to get candidates: {response.status_code}")
            
    except Exception as e:
        print(f"Error testing candidate resume download: {str(e)}")
    
    print("\n=== TEST COMPLETE ===")

if __name__ == "__main__":
    test_download_endpoints()
