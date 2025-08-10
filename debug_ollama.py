#!/usr/bin/env python3
"""
Debug Ollama client response format
"""
import asyncio
import ollama

async def debug_ollama():
    print("🔍 Debugging Ollama client response...")
    
    try:
        client = ollama.AsyncClient()
        response = await client.list()
        
        print("📋 Raw response from ollama.AsyncClient().list():")
        print(f"Type: {type(response)}")
        print(f"Response: {response}")
        
        if isinstance(response, dict):
            print("\n📊 Response keys:", list(response.keys()))
            
            if 'models' in response:
                print(f"\n🤖 Models count: {len(response['models'])}")
                for i, model in enumerate(response['models']):
                    print(f"Model {i}: {model}")
                    print(f"  Type: {type(model)}")
                    if isinstance(model, dict):
                        print(f"  Keys: {list(model.keys())}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(debug_ollama())
