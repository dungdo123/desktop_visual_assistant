# Model Selector for Virtual Assistant
import requests
import json

class OllamaModelSelector:
    def __init__(self):
        self.ollama_url = "http://localhost:11434/api"
        self.available_models = []
        
    def get_available_models(self):
        """Get list of available models from Ollama"""
        try:
            response = requests.get(f"{self.ollama_url}/tags", timeout=5)
            response.raise_for_status()
            
            data = response.json()
            self.available_models = [model['name'] for model in data.get('models', [])]
            return self.available_models
            
        except requests.exceptions.RequestException as e:
            print(f"Error connecting to Ollama: {e}")
            print("Make sure Ollama is running: ollama serve")
            return []
    
    def test_model(self, model_name):
        """Test if a model is working"""
        try:
            payload = {
                "model": model_name,
                "prompt": "Hello",
                "stream": False
            }
            
            print(f"Loading {model_name} (this may take a moment for first use)...")
            response = requests.post(f"{self.ollama_url}/generate", json=payload, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            return True, result.get('response', 'No response')
            
        except requests.exceptions.Timeout:
            return False, "Model loading timed out (60s). Try again or use a smaller model."
        except requests.exceptions.ConnectionError:
            return False, "Cannot connect to Ollama. Make sure 'ollama serve' is running."
        except Exception as e:
            return False, str(e)
    
    def recommend_model(self):
        """Recommend the best model based on available ones"""
        if not self.available_models:
            return None
            
        # Priority order for recommendations
        priority_models = [
            "llama3.2:latest",
            "deepseek-coder:6.7b-instruct", 
            "deepseek-coder:1.3b-instruct",
            "gemma3n:latest"
        ]
        
        for model in priority_models:
            if model in self.available_models:
                return model
                
        # Return first available model if none match priority
        return self.available_models[0]

if __name__ == "__main__":
    selector = OllamaModelSelector()
    
    print("Checking available Ollama models...")
    models = selector.get_available_models()
    
    if models:
        print(f"Available models: {models}")
        
        recommended = selector.recommend_model()
        print(f"Recommended model: {recommended}")
        
        # Test the recommended model
        if recommended:
            print(f"Testing {recommended}...")
            success, response = selector.test_model(recommended)
            if success:
                print(f"Model working! Sample response: {response[:100]}...")
            else:
                print(f"Model test failed: {response}")
    else:
        print("No models found. Make sure Ollama is running.")
