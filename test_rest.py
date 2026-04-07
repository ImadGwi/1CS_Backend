import requests
import json

def test_rest():
    token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI4Iiwicm9sZSI6InN0dWRlbnQiLCJleHAiOjE3NzU1MDU4ODcsImNyZWF0ZWRfYXQiOiIyMDI2LTA0LTA2VDE1OjA0OjQ3Ljk0Mjk2MyswMDowMCJ9.VxtDTxy1s3CnuiLPM2pIy1AoG8qIIxNnH_40YS8-7d0"
    base_url = "http://localhost:8000/api/message"
    headers = {"Authorization": f"Bearer {token}"}
    
    # 1. Get history
    print("Testing GET /group/1...")
    get_res = requests.get(f"{base_url}/group/1", headers=headers)
    print(f"Status: {get_res.status_code}")
    print(f"Body: {get_res.text[:200]}...")
    
    # 2. Get unread count
    print("\nTesting GET /unread-count...")
    count_res = requests.get(f"{base_url}/unread-count", headers=headers)
    print(f"Status: {count_res.status_code}")
    print(f"Body: {count_res.text}")
    
    # 3. Mark as read
    print("\nTesting POST /group/1/read...")
    read_res = requests.post(f"{base_url}/group/1/read", headers=headers)
    print(f"Status: {read_res.status_code}")
    print(f"Body: {read_res.text}")

if __name__ == "__main__":
    test_rest()
