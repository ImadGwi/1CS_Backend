import asyncio
import websockets
import json

async def test_ws():
    token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI4Iiwicm9sZSI6InN0dWRlbnQiLCJleHAiOjE3NzU1MDU4ODcsImNyZWF0ZWRfYXQiOiIyMDI2LTA0LTA2VDE1OjA0OjQ3Ljk0Mjk2MyswMDowMCJ9.VxtDTxy1s3CnuiLPM2pIy1AoG8qIIxNnH_40YS8-7d0"
    group_id = 1
    url = f"ws://localhost:8000/api/message/ws/group/{group_id}?token={token}"
    
    print(f"Connecting to {url}...")
    try:
        async with websockets.connect(url) as websocket:
            print("Connected!")
            
            # Send a test message
            message = {
                "messageType": "text",
                "content": "Hello from automated test!"
            }
            await websocket.send(json.dumps(message))
            print(f"Sent: {message}")
            
            # Wait for response (broadcast)
            response = await websocket.recv()
            print(f"Received: {response}")
            
    except Exception as e:
        print(f"Failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_ws())
