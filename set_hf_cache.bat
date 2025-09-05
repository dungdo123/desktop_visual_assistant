@echo off
REM Method 2: Set environment variables permanently via batch file
REM Run this as Administrator to set system-wide environment variables

setx HF_HOME "D:\huggingface_cache" /M
setx TRANSFORMERS_CACHE "D:\huggingface_cache\transformers" /M
setx HF_DATASETS_CACHE "D:\huggingface_cache\datasets" /M
setx HF_HUB_CACHE "D:\huggingface_cache\hub" /M

echo Environment variables set successfully!
echo Please restart your command prompt or IDE for changes to take effect.
pause


