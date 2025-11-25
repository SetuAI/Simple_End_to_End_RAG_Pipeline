import requests
import json
import os

# Create a dummy PDF for testing
def create_dummy_pdf():
    # Simple manual PDF creation to avoid dependency issues if FPDF isn't there
    content = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n3 0 obj\n<< /Type /Page /Parent 2 0 R /Resources << /Font << /F1 4 0 R >> >> /MediaBox [0 0 612 792] /Contents 5 0 R >>\nendobj\n4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n5 0 obj\n<< /Length 44 >>\nstream\nBT\n/F1 24 Tf\n100 700 Td\n(Nvidia revenue is growing!) Tj\nET\nendstream\nendobj\nxref\n0 6\n0000000000 65535 f \n0000000010 00000 n \n0000000060 00000 n \n0000000117 00000 n \n0000000263 00000 n \n0000000351 00000 n \ntrailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n446\n%%EOF"
    
    with open("test_doc.pdf", "wb") as f:
        f.write(content)
    print("✅ Created dummy PDF: test_doc.pdf")

def run_test():
    base_url = "http://localhost:8000/api/v1"
    
    # 1. Create the dummy file
    create_dummy_pdf()
    
    # 2. Upload (Ingest)
    print(f"\n🚀 Uploading PDF to {base_url}/ingest...")
    try:
        files = {'file': open('test_doc.pdf', 'rb')}
        response = requests.post(f"{base_url}/ingest", files=files)
        
        if response.status_code == 200:
            print("✅ Ingestion Success:", response.json())
        else:
            print("❌ Ingestion Failed:", response.text)
            return
    except Exception as e:
        print(f"❌ Connection Failed: {e}")
        print("   (Is your Docker container running?)")
        return

    # 3. Chat (Retrieval)
    print(f"\n💬 Asking Question to {base_url}/chat...")
    payload = {
        "question": "What is growing?",
        "session_id": "test_session_1"
    }
    
    # Use stream=True to handle the Server-Sent Events
    with requests.post(f"{base_url}/chat", json=payload, stream=True) as r:
        if r.status_code == 200:
            print("✅ Receiving Stream:")
            for line in r.iter_lines():
                if line:
                    decoded_line = line.decode('utf-8')
                    # Parse the SSE format "data: {...}"
                    if decoded_line.startswith("data: "):
                        json_str = decoded_line.replace("data: ", "")
                        try:
                            data = json.loads(json_str)
                            if data['type'] == 'token':
                                print(data['content'], end="", flush=True)
                            elif data['type'] == 'sources':
                                print("\n\n📚 Sources Found:")
                                print(data['content'])
                        except:
                            pass
            print("\n")
        else:
            print("❌ Chat Failed:", r.text)

    # Cleanup
    if os.path.exists("test_doc.pdf"):
        os.remove("test_doc.pdf")

if __name__ == "__main__":
    run_test()