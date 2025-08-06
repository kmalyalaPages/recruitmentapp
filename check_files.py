import os

def check_file_integrity():
    upload_dir = "uploads"
    print("=== CHECKING FILE INTEGRITY ===")
    
    if not os.path.exists(upload_dir):
        print(f"Upload directory {upload_dir} does not exist")
        return
    
    files = os.listdir(upload_dir)
    print(f"Found {len(files)} files in uploads directory:")
    
    for filename in files:
        filepath = os.path.join(upload_dir, filename)
        try:
            # Get file info
            file_size = os.path.getsize(filepath)
            file_extension = filename.lower().split('.')[-1]
            
            print(f"\nFile: {filename}")
            print(f"  Size: {file_size} bytes")
            print(f"  Extension: {file_extension}")
            
            # Try to read first few bytes to check if file is readable
            with open(filepath, 'rb') as f:
                first_bytes = f.read(16)
                print(f"  First 16 bytes: {first_bytes.hex()}")
                
                # Check for common file signatures
                if file_extension == 'docx':
                    # DOCX files start with PK (ZIP signature)
                    if first_bytes.startswith(b'PK'):
                        print("  ✓ DOCX signature detected (PK)")
                    else:
                        print("  ✗ Invalid DOCX signature")
                elif file_extension == 'pdf':
                    # PDF files start with %PDF
                    if first_bytes.startswith(b'%PDF'):
                        print("  ✓ PDF signature detected")
                    else:
                        print("  ✗ Invalid PDF signature")
                else:
                    print(f"  ? Unknown file type: {file_extension}")
                    
        except Exception as e:
            print(f"  ✗ Error reading file: {str(e)}")
    
    print("\n=== CHECK COMPLETE ===")

if __name__ == "__main__":
    check_file_integrity()
