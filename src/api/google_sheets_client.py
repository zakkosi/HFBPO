import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os
import datetime
from typing import List, Dict, Any

class GoogleSheetsClient:
    """
    Client for interacting with Google Sheets to track video status.
    Sheet Name: "Video Log"
    Columns: Timestamp, VideoID, Prompt, Status, ArmIndex, Reward
    """
    
    def __init__(self, credentials_path: str = "GOOGLE_SHEETS_CREDENTIALS.json", sheet_id: str = None):
        self.scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
        
        if not os.path.exists(credentials_path):
            print(f"[Sheets] Warning: Credentials file not found at {credentials_path}")
            self.client = None
            self.sheet = None
            return

        try:
            self.creds = ServiceAccountCredentials.from_json_keyfile_name(credentials_path, self.scope)
            self.client = gspread.authorize(self.creds)
            
            if sheet_id:
                self.sheet = self.client.open_by_key(sheet_id).sheet1
            else:
                # Fallback or error
                print("[Sheets] Warning: Spreadsheet ID not provided")
                self.sheet = None
                
        except Exception as e:
            print(f"[Sheets] Error initializing: {e}")
            self.client = None
            self.sheet = None

    def log_video(self, video_id: str, prompt: str, arm_index: int):
        """
        Log a newly generated video.
        """
        if not self.sheet: return
        
        timestamp = datetime.datetime.now().isoformat()
        row = [timestamp, video_id, prompt, "PENDING", arm_index, ""]
        try:
            self.sheet.append_row(row)
            print(f"[Sheets] Logged video {video_id}")
        except Exception as e:
            print(f"[Sheets] Error logging video: {e}")

    def get_pending_videos(self) -> List[Dict[str, Any]]:
        """
        Get videos that are PENDING and older than 6 hours.
        """
        if not self.sheet: return []
        
        try:
            records = self.sheet.get_all_records()
            pending = []
            now = datetime.datetime.now()
            
            for i, record in enumerate(records):
                # Check status
                if record.get("Status") != "PENDING":
                    continue
                    
                # Check time
                ts_str = record.get("Timestamp")
                try:
                    ts = datetime.datetime.fromisoformat(ts_str)
                    age = now - ts
                    if age.total_seconds() >= 6 * 3600: # 6 hours
                        # Return record with row index (1-based, +1 for header)
                        record['row_index'] = i + 2 
                        pending.append(record)
                except ValueError:
                    continue
                    
            return pending
        except Exception as e:
            print(f"[Sheets] Error fetching pending videos: {e}")
            return []

    def update_video_status(self, row_index: int, status: str, reward: float = None):
        """
        Update status and reward for a video.
        """
        if not self.sheet: return
        
        try:
            # Update Status (Column 4)
            self.sheet.update_cell(row_index, 4, status)
            
            # Update Reward (Column 6) if provided
            if reward is not None:
                self.sheet.update_cell(row_index, 6, reward)
                
            print(f"[Sheets] Updated row {row_index} to {status}")
        except Exception as e:
            print(f"[Sheets] Error updating status: {e}")
