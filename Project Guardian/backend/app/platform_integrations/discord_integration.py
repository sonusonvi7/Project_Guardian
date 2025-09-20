"""
Discord API Integration for Project Guardian
Handles OAuth authentication and data collection from Discord
"""

import requests
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class DiscordIntegration:
    """Discord platform integration"""
    
    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.base_url = "https://discord.com/api/v10"
        self.oauth_url = "https://discord.com/api/oauth2"
        
    def get_authorization_url(self, redirect_uri: str, state: str = None) -> str:
        """Generate Discord OAuth authorization URL"""
        params = {
            'client_id': self.client_id,
            'redirect_uri': redirect_uri,
            'response_type': 'code',
            'scope': 'identify guilds messages.read',  # Limited scope for privacy
        }
        
        if state:
            params['state'] = state
            
        query_string = '&'.join([f"{k}={v}" for k, v in params.items()])
        return f"{self.oauth_url}/authorize?{query_string}"
    
    def exchange_code_for_token(self, code: str, redirect_uri: str) -> Dict:
        """Exchange authorization code for access token"""
        data = {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'grant_type': 'authorization_code',
            'code': code,
            'redirect_uri': redirect_uri,
        }
        
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
        }
        
        try:
            response = requests.post(
                f"{self.oauth_url}/token",
                data=data,
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Discord token exchange failed: {e}")
            raise
    
    def get_user_info(self, access_token: str) -> Dict:
        """Get Discord user information"""
        headers = {
            'Authorization': f'Bearer {access_token}',
        }
        
        try:
            response = requests.get(
                f"{self.base_url}/users/@me",
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Discord user info request failed: {e}")
            raise
    
    def get_guilds(self, access_token: str) -> List[Dict]:
        """Get user's Discord servers (guilds)"""
        headers = {
            'Authorization': f'Bearer {access_token}',
        }
        
        try:
            response = requests.get(
                f"{self.base_url}/users/@me/guilds",
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Discord guilds request failed: {e}")
            raise
    
    def get_recent_messages(self, access_token: str, guild_id: str = None, limit: int = 50) -> List[Dict]:
        """
        Get recent messages from Discord
        Note: This is a simplified implementation. In production, you'd need
        to handle multiple channels and implement proper message collection.
        """
        # This is a placeholder implementation
        # In reality, Discord's API requires specific channel access
        # and the bot would need appropriate permissions
        
        headers = {
            'Authorization': f'Bearer {access_token}',
        }
        
        try:
            # Get user's guilds first
            guilds = self.get_guilds(access_token)
            
            messages = []
            for guild in guilds[:3]:  # Limit to first 3 guilds for demo
                try:
                    # Get channels for each guild
                    response = requests.get(
                        f"{self.base_url}/guilds/{guild['id']}/channels",
                        headers=headers,
                        timeout=10
                    )
                    response.raise_for_status()
                    channels = response.json()
                    
                    # Get messages from text channels
                    for channel in channels:
                        if channel.get('type') == 0:  # Text channel
                            try:
                                msg_response = requests.get(
                                    f"{self.base_url}/channels/{channel['id']}/messages",
                                    headers=headers,
                                    params={'limit': min(limit, 10)},
                                    timeout=10
                                )
                                msg_response.raise_for_status()
                                channel_messages = msg_response.json()
                                
                                for msg in channel_messages:
                                    messages.append({
                                        'id': msg['id'],
                                        'content': msg['content'],
                                        'author': msg['author']['username'],
                                        'channel': channel['name'],
                                        'guild': guild['name'],
                                        'timestamp': msg['timestamp'],
                                        'platform': 'discord'
                                    })
                                    
                                if len(messages) >= limit:
                                    break
                                    
                            except requests.RequestException:
                                continue  # Skip channels we can't access
                                
                except requests.RequestException:
                    continue  # Skip guilds we can't access
                    
            return messages[:limit]
            
        except requests.RequestException as e:
            logger.error(f"Discord messages request failed: {e}")
            return []
    
    def analyze_activity_patterns(self, messages: List[Dict]) -> Dict:
        """Analyze Discord activity patterns for anomaly detection"""
        if not messages:
            return {
                'message_count': 0,
                'unique_channels': 0,
                'unique_guilds': 0,
                'avg_message_length': 0,
                'activity_hours': [],
                'recent_activity': False
            }
        
        # Calculate basic metrics
        message_count = len(messages)
        unique_channels = len(set(msg['channel'] for msg in messages))
        unique_guilds = len(set(msg['guild'] for msg in messages))
        
        # Calculate average message length
        total_length = sum(len(msg['content']) for msg in messages)
        avg_message_length = total_length / message_count if message_count > 0 else 0
        
        # Analyze activity hours
        activity_hours = []
        for msg in messages:
            try:
                timestamp = datetime.fromisoformat(msg['timestamp'].replace('Z', '+00:00'))
                activity_hours.append(timestamp.hour)
            except:
                continue
        
        # Check for recent activity (last 24 hours)
        recent_activity = False
        now = datetime.utcnow()
        for msg in messages:
            try:
                timestamp = datetime.fromisoformat(msg['timestamp'].replace('Z', '+00:00'))
                if now - timestamp < timedelta(hours=24):
                    recent_activity = True
                    break
            except:
                continue
        
        return {
            'message_count': message_count,
            'unique_channels': unique_channels,
            'unique_guilds': unique_guilds,
            'avg_message_length': avg_message_length,
            'activity_hours': activity_hours,
            'recent_activity': recent_activity,
            'platform': 'discord'
        }
    
    def refresh_token(self, refresh_token: str) -> Dict:
        """Refresh Discord access token"""
        data = {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'grant_type': 'refresh_token',
            'refresh_token': refresh_token,
        }
        
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
        }
        
        try:
            response = requests.post(
                f"{self.oauth_url}/token",
                data=data,
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Discord token refresh failed: {e}")
            raise

# Demo usage
def demo_discord_integration():
    """Demonstrate Discord integration functionality"""
    # These would be set from environment variables in production
    client_id = "your_discord_client_id"
    client_secret = "your_discord_client_secret"
    
    discord = DiscordIntegration(client_id, client_secret)
    
    # Generate authorization URL
    auth_url = discord.get_authorization_url("http://localhost:3000/callback")
    print(f"Discord Authorization URL: {auth_url}")
    
    # In a real implementation, you would:
    # 1. Redirect user to auth_url
    # 2. Handle the callback with the authorization code
    # 3. Exchange code for token
    # 4. Use token to fetch user data and messages
    # 5. Analyze the data for potential risks
    
    print("Discord integration demo completed")

if __name__ == "__main__":
    demo_discord_integration()
