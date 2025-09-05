# Quick Test Script for Ollama Integration
import requests
import time

def test_ollama_connection():
    """Test if Ollama is running and accessible"""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        response.raise_for_status()
        print("✅ Ollama is running and accessible")
        return True
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Ollama")
        print("   Make sure Ollama is running: ollama serve")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_model_loading(model_name="deepseek-coder:1.3b-instruct"):
    """Test loading a specific model"""
    print(f"\n🧪 Testing model: {model_name}")
    print("   (First load can take 30-60 seconds)")
    
    try:
        payload = {
            "model": model_name,
            "prompt": "Say hello in one word",
            "stream": False
        }
        
        start_time = time.time()
        response = requests.post("http://localhost:11434/api/generate", json=payload, timeout=120)
        end_time = time.time()
        
        response.raise_for_status()
        result = response.json()
        answer = result.get('response', 'No response')
        
        print(f"✅ Model loaded successfully in {end_time - start_time:.1f} seconds")
        print(f"   Response: {answer}")
        return True
        
    except requests.exceptions.Timeout:
        print("❌ Model loading timed out (120s)")
        print("   Try a smaller model like deepseek-coder:1.3b-instruct")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def recommend_best_model():
    """Recommend the best model based on size and performance"""
    models = [
        ("deepseek-coder:1.3b-instruct", "Fastest, good for coding"),
        ("llama3.2:latest", "Balanced performance"),
        ("deepseek-coder:6.7b-instruct", "Better quality, slower"),
        ("gemma3n:latest", "Large model, slowest")
    ]
    
    print("\n📋 Model Recommendations:")
    for model, description in models:
        print(f"   • {model}: {description}")

if __name__ == "__main__":
    print("🔍 Quick Ollama Test")
    print("=" * 40)
    
    # Test connection
    if not test_ollama_connection():
        exit(1)
    
    # Show recommendations
    recommend_best_model()
    
    # Test a model
    print("\n" + "=" * 40)
    test_model_loading("deepseek-coder:1.3b-instruct")
    
    print("\n✅ Test complete! You can now run the virtual assistant.")
