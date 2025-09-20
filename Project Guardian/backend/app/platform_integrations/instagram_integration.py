"""
Instagram API Integration for Project Guardian
Handles Instagram Basic Display API integration for monitoring
"""

import requests
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class InstagramIntegration:
    """Instagram platform integration using Instagram Basic Display API"""
    
    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.base_url = "https://graph.instagram.com"
        self.auth_url = "https://api.instagram.com/oauth"
        
    def get_authorization_url(self, redirect_uri: str, state: str = None) -> str:
        """Generate Instagram OAuth authorization URL"""
        params = {
            'client_id': self.client_id,
            'redirect_uri': redirect_uri,
            'scope': 'user_profile,user_media',  # Limited scope for privacy
            'response_type': 'code',
        }
        
        if state:
            params['state'] = state
            
        query_string = '&'.join([f"{k}={v}" for k, v in params.items()])
        return f"{self.auth_url}/authorize?{query_string}"
    
    def exchange_code_for_token(self, code: str, redirect_uri: str) -> Dict:
        """Exchange authorization code for access token"""
        data = {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'grant_type': 'authorization_code',
            'redirect_uri': redirect_uri,
            'code': code,
        }
        
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
        }
        
        try:
            response = requests.post(
                f"{self.auth_url}/access_token",
                data=data,
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Instagram token exchange failed: {e}")
            raise
    
    def get_user_info(self, access_token: str) -> Dict:
        """Get Instagram user information"""
        params = {
            'fields': 'id,username,account_type,media_count',
            'access_token': access_token,
        }
        
        try:
            response = requests.get(
                f"{self.base_url}/me",
                params=params,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Instagram user info request failed: {e}")
            raise
    
    def get_user_media(self, access_token: str, limit: int = 25) -> List[Dict]:
        """Get user's recent media posts"""
        params = {
            'fields': 'id,caption,media_type,media_url,thumbnail_url,timestamp,permalink',
            'limit': limit,
            'access_token': access_token,
        }
        
        try:
            response = requests.get(
                f"{self.base_url}/me/media",
                params=params,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            return data.get('data', [])
        except requests.RequestException as e:
            logger.error(f"Instagram media request failed: {e}")
            return []
    
    def get_media_insights(self, media_id: str, access_token: str) -> Dict:
        """Get insights for a specific media post"""
        params = {
            'metric': 'impressions,reach,likes,comments,shares,saves',
            'access_token': access_token,
        }
        
        try:
            response = requests.get(
                f"{self.base_url}/{media_id}/insights",
                params=params,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Instagram insights request failed: {e}")
            return {}
    
    def analyze_content_patterns(self, media_posts: List[Dict]) -> Dict:
        """Analyze Instagram content patterns for risk assessment"""
        if not media_posts:
            return {
                'post_count': 0,
                'avg_caption_length': 0,
                'media_types': {},
                'posting_frequency': 0,
                'recent_posts': 0,
                'hashtag_usage': 0,
                'platform': 'instagram'
            }
        
        # Calculate basic metrics
        post_count = len(media_posts)
        
        # Analyze captions
        captions = [post.get('caption', '') for post in media_posts if post.get('caption')]
        total_caption_length = sum(len(caption) for caption in captions)
        avg_caption_length = total_caption_length / len(captions) if captions else 0
        
        # Analyze media types
        media_types = {}
        for post in media_posts:
            media_type = post.get('media_type', 'unknown')
            media_types[media_type] = media_types.get(media_type, 0) + 1
        
        # Calculate posting frequency (posts per day)
        timestamps = []
        for post in media_posts:
            try:
                timestamp = datetime.fromisoformat(post['timestamp'].replace('Z', '+00:00'))
                timestamps.append(timestamp)
            except:
                continue
        
        posting_frequency = 0
        if len(timestamps) > 1:
            time_span = (max(timestamps) - min(timestamps)).total_seconds() / 86400  # days
            posting_frequency = len(timestamps) / max(time_span, 1)
        
        # Count recent posts (last 7 days)
        now = datetime.utcnow()
        recent_posts = sum(1 for ts in timestamps if now - ts < timedelta(days=7))
        
        # Analyze hashtag usage
        hashtag_count = 0
        for caption in captions:
            hashtag_count += caption.count('#')
        
        avg_hashtags = hashtag_count / len(captions) if captions else 0
        
        return {
            'post_count': post_count,
            'avg_caption_length': avg_caption_length,
            'media_types': media_types,
            'posting_frequency': posting_frequency,
            'recent_posts': recent_posts,
            'hashtag_usage': avg_hashtags,
            'platform': 'instagram'
        }
    
    def extract_text_content(self, media_posts: List[Dict]) -> List[str]:
        """Extract text content from Instagram posts for analysis"""
        text_content = []
        
        for post in media_posts:
            # Extract caption
            caption = post.get('caption', '')
            if caption:
                text_content.append(caption)
            
            # In a real implementation, you might also extract:
            # - Comments (if accessible)
            # - Hashtags
            # - Mentions
            # - Image descriptions (using AI vision)
        
        return text_content
    
    def refresh_token(self, access_token: str) -> Dict:
        """Refresh Instagram access token"""
        params = {
            'grant_type': 'ig_refresh_token',
            'access_token': access_token,
        }
        
        try:
            response = requests.get(
                f"{self.base_url}/refresh_access_token",
                params=params,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Instagram token refresh failed: {e}")
            raise

# Demo usage
def demo_instagram_integration():
    """Demonstrate Instagram integration functionality"""
    # These would be set from environment variables in production
    client_id = "your_instagram_client_id"
    client_secret = "your_instagram_client_secret"
    
    instagram = InstagramIntegration(client_id, client_secret)
    
    # Generate authorization URL
    auth_url = instagram.get_authorization_url("http://localhost:3000/callback")
    print(f"Instagram Authorization URL: {auth_url}")
    
    # In a real implementation, you would:
    # 1. Redirect user to auth_url
    # 2. Handle the callback with the authorization code
    # 3. Exchange code for token
    # 4. Use token to fetch user data and media
    # 5. Analyze the content for potential risks
    
    print("Instagram integration demo completed")

if __name__ == "__main__":
    demo_instagram_integration()
