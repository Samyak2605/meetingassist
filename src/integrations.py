"""
Integration module for Meeting Companion.
Handles Google Calendar and Notion API integrations.
"""

import os
import json
import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import requests

# Google Calendar imports
try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False

# Notion imports
try:
    from notion_client import Client
    NOTION_AVAILABLE = True
except ImportError:
    NOTION_AVAILABLE = False

logger = logging.getLogger(__name__)

class GoogleCalendarIntegration:
    """Handles Google Calendar integration."""
    
    def __init__(self, credentials_file: str = None, token_file: str = None):
        """
        Initialize Google Calendar integration.
        
        Args:
            credentials_file: Path to Google credentials JSON file
            token_file: Path to store/load OAuth token
        """
        self.credentials_file = credentials_file or os.getenv("GOOGLE_CREDENTIALS_FILE")
        self.token_file = token_file or os.getenv("GOOGLE_TOKEN_FILE", "token.json")
        self.service = None
        self.scopes = ['https://www.googleapis.com/auth/calendar']
        
        if GOOGLE_AVAILABLE and self.credentials_file:
            self._authenticate()
        else:
            logger.warning("Google Calendar integration not available")
    
    def _authenticate(self):
        """Authenticate with Google Calendar API."""
        try:
            creds = None
            
            # Load existing token
            if os.path.exists(self.token_file):
                creds = Credentials.from_authorized_user_file(self.token_file, self.scopes)
            
            # If no valid credentials, get new ones
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, self.scopes)
                    creds = flow.run_local_server(port=0)
                
                # Save credentials for next run
                with open(self.token_file, 'w') as token:
                    token.write(creds.to_json())
            
            self.service = build('calendar', 'v3', credentials=creds)
            logger.info("Google Calendar authentication successful")
            
        except Exception as e:
            logger.error(f"Failed to authenticate with Google Calendar: {e}")
            self.service = None
    
    def create_event(self, title: str, description: str, start_time: datetime, 
                    duration_minutes: int = 60, attendees: List[str] = None) -> Dict:
        """
        Create a calendar event.
        
        Args:
            title: Event title
            description: Event description
            start_time: Event start time
            duration_minutes: Event duration in minutes
            attendees: List of attendee email addresses
            
        Returns:
            Dictionary with event creation result
        """
        try:
            if not self.service:
                return {"error": "Google Calendar service not available"}
            
            end_time = start_time + timedelta(minutes=duration_minutes)
            
            event = {
                'summary': title,
                'description': description,
                'start': {
                    'dateTime': start_time.isoformat(),
                    'timeZone': 'UTC',
                },
                'end': {
                    'dateTime': end_time.isoformat(),
                    'timeZone': 'UTC',
                },
            }
            
            if attendees:
                event['attendees'] = [{'email': email} for email in attendees]
            
            created_event = self.service.events().insert(
                calendarId='primary', body=event).execute()
            
            logger.info(f"Created calendar event: {created_event.get('htmlLink')}")
            return {
                "success": True,
                "event_id": created_event.get('id'),
                "event_link": created_event.get('htmlLink'),
                "event": created_event
            }
            
        except Exception as e:
            logger.error(f"Failed to create calendar event: {e}")
            return {"error": str(e)}
    
    def create_follow_up_events(self, analysis_result: Dict) -> List[Dict]:
        """
        Create follow-up events based on meeting analysis.
        
        Args:
            analysis_result: Meeting analysis results
            
        Returns:
            List of created events
        """
        try:
            created_events = []
            gpt4_analysis = analysis_result.get("gpt4_analysis", {})
            follow_ups = gpt4_analysis.get("follow_ups", [])
            
            for follow_up in follow_ups:
                title = follow_up.get("meeting", "Follow-up Meeting")
                description = f"Purpose: {follow_up.get('purpose', 'Follow-up discussion')}"
                
                # Default to next week if no time specified
                start_time = datetime.now() + timedelta(days=7)
                
                result = self.create_event(
                    title=title,
                    description=description,
                    start_time=start_time,
                    duration_minutes=60
                )
                
                if result.get("success"):
                    created_events.append(result)
            
            logger.info(f"Created {len(created_events)} follow-up events")
            return created_events
            
        except Exception as e:
            logger.error(f"Failed to create follow-up events: {e}")
            return []

class NotionIntegration:
    """Handles Notion integration."""
    
    def __init__(self, api_key: str = None, database_id: str = None):
        """
        Initialize Notion integration.
        
        Args:
            api_key: Notion API key
            database_id: Notion database ID for storing meeting notes
        """
        self.api_key = api_key or os.getenv("NOTION_API_KEY")
        self.database_id = database_id or os.getenv("NOTION_DATABASE_ID")
        self.client = None
        
        if NOTION_AVAILABLE and self.api_key:
            self.client = Client(auth=self.api_key)
            logger.info("Notion integration initialized")
        else:
            logger.warning("Notion integration not available")
    
    def create_meeting_page(self, analysis_result: Dict, transcript: str = None) -> Dict:
        """
        Create a Notion page with meeting analysis.
        
        Args:
            analysis_result: Meeting analysis results
            transcript: Full transcript (optional)
            
        Returns:
            Dictionary with page creation result
        """
        try:
            if not self.client or not self.database_id:
                return {"error": "Notion client or database ID not available"}
            
            # Prepare page content
            gpt4_analysis = analysis_result.get("gpt4_analysis", {})
            
            # Create page properties
            properties = {
                "Title": {
                    "title": [
                        {
                            "text": {
                                "content": gpt4_analysis.get("summary", "Meeting Analysis")
                            }
                        }
                    ]
                },
                "Date": {
                    "date": {
                        "start": datetime.now().isoformat()
                    }
                },
                "Status": {
                    "select": {
                        "name": "Completed"
                    }
                }
            }
            
            # Create page content
            children = []
            
            # Add summary
            if gpt4_analysis.get("summary"):
                children.append({
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {
                        "rich_text": [
                            {
                                "type": "text",
                                "text": {
                                    "content": f"Summary: {gpt4_analysis['summary']}"
                                }
                            }
                        ]
                    }
                })
            
            # Add key decisions
            if gpt4_analysis.get("key_decisions"):
                children.append({
                    "object": "block",
                    "type": "heading_2",
                    "heading_2": {
                        "rich_text": [
                            {
                                "type": "text",
                                "text": {
                                    "content": "Key Decisions"
                                }
                            }
                        ]
                    }
                })
                
                for decision in gpt4_analysis["key_decisions"]:
                    children.append({
                        "object": "block",
                        "type": "bulleted_list_item",
                        "bulleted_list_item": {
                            "rich_text": [
                                {
                                    "type": "text",
                                    "text": {
                                        "content": f"{decision.get('decision', '')} (by {decision.get('speaker', 'Unknown')})"
                                    }
                                }
                            ]
                        }
                    })
            
            # Add action items
            if gpt4_analysis.get("action_items"):
                children.append({
                    "object": "block",
                    "type": "heading_2",
                    "heading_2": {
                        "rich_text": [
                            {
                                "type": "text",
                                "text": {
                                    "content": "Action Items"
                                }
                            }
                        ]
                    }
                })
                
                for item in gpt4_analysis["action_items"]:
                    children.append({
                        "object": "block",
                        "type": "to_do",
                        "to_do": {
                            "rich_text": [
                                {
                                    "type": "text",
                                    "text": {
                                        "content": f"{item.get('task', '')} (assigned to: {item.get('assignee', 'TBD')})"
                                    }
                                }
                            ],
                            "checked": False
                        }
                    })
            
            # Add transcript if provided
            if transcript:
                children.append({
                    "object": "block",
                    "type": "heading_2",
                    "heading_2": {
                        "rich_text": [
                            {
                                "type": "text",
                                "text": {
                                    "content": "Full Transcript"
                                }
                            }
                        ]
                    }
                })
                
                # Split transcript into chunks for Notion
                transcript_chunks = [transcript[i:i+2000] for i in range(0, len(transcript), 2000)]
                for chunk in transcript_chunks:
                    children.append({
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {
                            "rich_text": [
                                {
                                    "type": "text",
                                    "text": {
                                        "content": chunk
                                    }
                                }
                            ]
                        }
                    })
            
            # Create the page
            page = self.client.pages.create(
                parent={"database_id": self.database_id},
                properties=properties,
                children=children
            )
            
            logger.info(f"Created Notion page: {page['id']}")
            return {
                "success": True,
                "page_id": page["id"],
                "page_url": page["url"],
                "page": page
            }
            
        except Exception as e:
            logger.error(f"Failed to create Notion page: {e}")
            return {"error": str(e)}
    
    def update_database_schema(self) -> Dict:
        """
        Update Notion database schema for meeting notes.
        
        Returns:
            Dictionary with schema update result
        """
        try:
            if not self.client or not self.database_id:
                return {"error": "Notion client or database ID not available"}
            
            # Get current database
            database = self.client.databases.retrieve(database_id=self.database_id)
            
            # Define required properties
            required_properties = {
                "Title": {"title": {}},
                "Date": {"date": {}},
                "Status": {
                    "select": {
                        "options": [
                            {"name": "Scheduled", "color": "blue"},
                            {"name": "In Progress", "color": "yellow"},
                            {"name": "Completed", "color": "green"},
                            {"name": "Cancelled", "color": "red"}
                        ]
                    }
                },
                "Participants": {"multi_select": {}},
                "Action Items": {"number": {}},
                "Decisions": {"number": {}},
                "Sentiment": {"select": {
                    "options": [
                        {"name": "Positive", "color": "green"},
                        {"name": "Neutral", "color": "gray"},
                        {"name": "Negative", "color": "red"}
                    ]
                }}
            }
            
            # Update database properties
            update_properties = {}
            for prop_name, prop_config in required_properties.items():
                if prop_name not in database["properties"]:
                    update_properties[prop_name] = prop_config
            
            if update_properties:
                self.client.databases.update(
                    database_id=self.database_id,
                    properties=update_properties
                )
                logger.info(f"Updated database schema with {len(update_properties)} new properties")
            
            return {"success": True, "updated_properties": list(update_properties.keys())}
            
        except Exception as e:
            logger.error(f"Failed to update database schema: {e}")
            return {"error": str(e)}

class IntegrationManager:
    """Manages all integrations."""
    
    def __init__(self):
        """Initialize integration manager."""
        self.google_calendar = GoogleCalendarIntegration()
        self.notion = NotionIntegration()
    
    def sync_meeting_analysis(self, analysis_result: Dict, transcript: str = None) -> Dict:
        """
        Sync meeting analysis to all available integrations.
        
        Args:
            analysis_result: Meeting analysis results
            transcript: Full transcript (optional)
            
        Returns:
            Dictionary with sync results
        """
        try:
            sync_results = {
                "google_calendar": {},
                "notion": {},
                "success": True
            }
            
            # Sync to Google Calendar
            if self.google_calendar.service:
                calendar_events = self.google_calendar.create_follow_up_events(analysis_result)
                sync_results["google_calendar"] = {
                    "success": True,
                    "events_created": len(calendar_events),
                    "events": calendar_events
                }
            else:
                sync_results["google_calendar"] = {"success": False, "error": "Service not available"}
            
            # Sync to Notion
            if self.notion.client:
                notion_result = self.notion.create_meeting_page(analysis_result, transcript)
                sync_results["notion"] = notion_result
            else:
                sync_results["notion"] = {"success": False, "error": "Service not available"}
            
            logger.info("Meeting analysis synced to integrations")
            return sync_results
            
        except Exception as e:
            logger.error(f"Failed to sync meeting analysis: {e}")
            return {"success": False, "error": str(e)}

