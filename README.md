# AI Reel Generator

An AI-powered video reel generator built with Flask, ElevenLabs, and ffmpeg.

## What it does
- Upload multiple images
- Enter text for AI voiceover
- App generates a video reel with ElevenLabs voice + your images

## Tech Stack
- Python + Flask
- ElevenLabs API
- ffmpeg
- Bootstrap 5

## Setup

### 1. Install dependencies
pip install -r requirements.txt

### 2. Install ffmpeg
Download from https://ffmpeg.org and add to PATH

### 3. Configure API key
Create config.py and add:
ELEVENLABS_API_KEY = your_api_key_here

### 4. Run
Terminal 1 - Web server:
python main.py

Terminal 2 - Background worker:
python generate.py

### 5. Open
http://127.0.0.1:5000
