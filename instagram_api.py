from instagrapi import Client
import os

class InstagramAPI:
    def __init__(self, config):
        self.config = config
        self.client = None
    
    def login(self, username, password):
        """Login to Instagram"""
        try:
            self.client = Client()
            self.client.login(username, password)
            return True
        except Exception as e:
            print(f"Login error: {str(e)}")
            return False
    
    def test_connection(self):
        """Test connection to Instagram"""
        try:
            username = self.config.get("instagram_username", "").strip()
            password = self.config.get("instagram_password", "").strip()
            
            if not username or not password:
                return None
            
            if not self.client:
                if not self.login(username, password):
                    return None
            
            user_info = self.client.account_info()
            return user_info.username
            
        except Exception as e:
            print(f"Connection test error: {str(e)}")
            return None
    
    def upload_media(self, media_path, caption):
        """Upload media to Instagram"""
        try:
            username = self.config.get("instagram_username", "").strip()
            password = self.config.get("instagram_password", "").strip()
            
            if not username or not password:
                raise Exception("Instagram username and password are required")
            
            if not os.path.exists(media_path):
                raise Exception(f"Media file not found: {media_path}")
            
            # Login if not already logged in
            if not self.client:
                if not self.login(username, password):
                    raise Exception("Login failed")
            
            # Determine if it's an image or video
            ext = os.path.splitext(media_path)[1].lower()
            is_video = ext in ['.mp4', '.mov']
            
            if is_video:
                media = self.client.video_upload(media_path, caption)
            else:
                media = self.client.photo_upload(media_path, caption)
            
            return media.pk if media else None
            
        except Exception as e:
            print(f"Upload error: {str(e)}")
            raise e
