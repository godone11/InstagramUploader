# 📸 Instagram Uploader

A dedicated desktop application for uploading content to Instagram using **instagrapi**.

## ✨ Features

- **Direct Upload** - Upload files directly from your computer (no hosting needed!)
- **Image & Video Support** - Upload photos and videos
- **Caption Support** - Add captions to your posts
- **Media Preview** - See your image before uploading
- **Upload History** - Track all your uploads
- **Dark/Light Mode** - Toggle between themes
- **Clean UI** - Instagram-themed interface with preview panel

## 🚀 Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure the App

1. Launch the app: `Launch InstagramUploader.bat` or `python app.py`
2. Enter your **Instagram username**
3. Enter your **Instagram password**
4. Click **Save Credentials**
5. Click **Test Connection**

**That's it!** No API keys, no developer accounts, just your Instagram login.

## 📖 Usage

1. **Browse** for your image or video file
2. See the preview on the right
3. Enter **caption** (optional)
4. Click **🚀 UPLOAD TO INSTAGRAM**

## ⚠️ Important Notes

- Uses `instagrapi` library (unofficial but fully functional)
- Works with regular Instagram accounts (no Business account needed)
- Your credentials are stored locally in `config.json`
- First login may require 2FA verification

## 🔧 Configuration

All settings are stored in `config.json`:
- Instagram username
- Instagram password (stored locally)
- Theme preference
- Upload history

## 🎨 Dark/Light Mode

Toggle anytime with the ☀️/🌙 button in the top right.

## 🖼️ Preview Panel

The right panel shows:
- **Media Preview** - See your image/video
- **Media Information** - File details
- **Upload Preview** - Validation status

---

**Built for personal use with instagrapi.**

