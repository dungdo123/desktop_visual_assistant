# How to Change Hugging Face Cache Directory to D Drive

## Method 1: Environment Variables (Recommended)

### Option A: Set in Python Code
```python
import os
os.environ['HF_HOME'] = r'D:\huggingface_cache'
os.environ['TRANSFORMERS_CACHE'] = r'D:\huggingface_cache\transformers'
os.environ['HF_DATASETS_CACHE'] = r'D:\huggingface_cache\datasets'
os.environ['HF_HUB_CACHE'] = r'D:\huggingface_cache\hub'
```

### Option B: Set System Environment Variables
1. **Via Windows Settings:**
   - Press `Win + R`, type `sysdm.cpl`, press Enter
   - Click "Environment Variables"
   - Under "System Variables", click "New"
   - Add these variables:
     - `HF_HOME` = `D:\huggingface_cache`
     - `TRANSFORMERS_CACHE` = `D:\huggingface_cache\transformers`
     - `HF_DATASETS_CACHE` = `D:\huggingface_cache\datasets`
     - `HF_HUB_CACHE` = `D:\huggingface_cache\hub`

2. **Via Command Prompt (as Administrator):**
   ```cmd
   setx HF_HOME "D:\huggingface_cache" /M
   setx TRANSFORMERS_CACHE "D:\huggingface_cache\transformers" /M
   setx HF_DATASETS_CACHE "D:\huggingface_cache\datasets" /M
   setx HF_HUB_CACHE "D:\huggingface_cache\hub" /M
   ```

### Option C: Set User Environment Variables (No Admin Required)
```cmd
setx HF_HOME "D:\huggingface_cache"
setx TRANSFORMERS_CACHE "D:\huggingface_cache\transformers"
setx HF_DATASETS_CACHE "D:\huggingface_cache\datasets"
setx HF_HUB_CACHE "D:\huggingface_cache\hub"
```

## Method 2: Create .env File
Create a `.env` file in your project root:
```
HF_HOME=D:\huggingface_cache
TRANSFORMERS_CACHE=D:\huggingface_cache\transformers
HF_DATASETS_CACHE=D:\huggingface_cache\datasets
HF_HUB_CACHE=D:\huggingface_cache\hub
```

Then load it in Python:
```python
from dotenv import load_dotenv
load_dotenv()
```

## Method 3: Command Line Arguments
When using Hugging Face CLI or transformers:
```bash
export HF_HOME="D:\huggingface_cache"
export TRANSFORMERS_CACHE="D:\huggingface_cache\transformers"
export HF_DATASETS_CACHE="D:\huggingface_cache\datasets"
export HF_HUB_CACHE="D:\huggingface_cache\hub"
```

## Verification
To verify the cache directory is set correctly:
```python
import os
from transformers import AutoTokenizer

print("Current cache directories:")
print(f"HF_HOME: {os.environ.get('HF_HOME', 'Not set')}")
print(f"TRANSFORMERS_CACHE: {os.environ.get('TRANSFORMERS_CACHE', 'Not set')}")
print(f"HF_DATASETS_CACHE: {os.environ.get('HF_DATASETS_CACHE', 'Not set')}")
print(f"HF_HUB_CACHE: {os.environ.get('HF_HUB_CACHE', 'Not set')}")

# Test by downloading a small model
tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")
```

## Important Notes
1. **Create the directory first:** Make sure `D:\huggingface_cache` exists before setting the environment variables
2. **Restart required:** After setting system environment variables, restart your command prompt/IDE
3. **Permissions:** Ensure the D drive has write permissions
4. **Existing cache:** If you already have cached models on C drive, you can move them to the new location

## Moving Existing Cache
If you want to move existing cached models:
1. Copy the entire `.cache\huggingface` folder from `C:\Users\[username]\.cache\huggingface` to `D:\huggingface_cache`
2. Set the environment variables as above
3. Delete the old cache folder to free up C drive space


