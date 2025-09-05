# Method 1: Set environment variable programmatically
import os

# Set the Hugging Face cache directory to D drive
os.environ['HF_HOME'] = r'D:\huggingface_cache'
os.environ['TRANSFORMERS_CACHE'] = r'D:\huggingface_cache\transformers'
os.environ['HF_DATASETS_CACHE'] = r'D:\huggingface_cache\datasets'
os.environ['HF_HUB_CACHE'] = r'D:\huggingface_cache\hub'

print("Hugging Face cache directories set to D drive:")
print(f"HF_HOME: {os.environ.get('HF_HOME')}")
print(f"TRANSFORMERS_CACHE: {os.environ.get('TRANSFORMERS_CACHE')}")
print(f"HF_DATASETS_CACHE: {os.environ.get('HF_DATASETS_CACHE')}")
print(f"HF_HUB_CACHE: {os.environ.get('HF_HUB_CACHE')}")


