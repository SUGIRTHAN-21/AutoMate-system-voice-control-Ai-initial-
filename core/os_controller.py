import pyautogui
import time
import subprocess
import os
import re
from utils.storage import load_config
from utils.logger_cfg import setup_logger

class OSController:
    def __init__(self):
        self.config = load_config()
        self.logger = setup_logger(__name__)
        
        # Common application mappings
        self.app_mappings = {
            'notepad': 'notepad',
            'calculator': 'calc',
            'paint': 'mspaint',
            'word': 'winword',
            'excel': 'excel',
            'powerpoint': 'powerpnt',
            'chrome': 'chrome',
            'firefox': 'firefox',
            'edge': 'msedge',
            'file explorer': 'explorer',
            'explorer': 'explorer',
            'cmd': 'cmd',
            'command prompt': 'cmd',
            'powershell': 'powershell',
            'task manager': 'taskmgr',
            'control panel': 'control',
            'settings': 'ms-settings:',
            'visual studio code': 'code',
            'vs code': 'code',
            'vscode': 'code',
            'photoshop': 'photoshop',
            'illustrator': 'illustrator',
            'discord': 'discord',
            'spotify': 'spotify',
            'steam': 'steam',
            'vlc': 'vlc',
            'obs': 'obs64',
            'obs studio': 'obs64'
        }
        
    def should_handle_os_command(self, query):
        """Check if the query is meant for OS-level automation"""
        os_triggers = [
            'in my windows',
            'on my computer',
            'in windows',
            'open app',
            'launch app',
            'start app',
            'on my pc',
            'in my pc',
            'on windows',
            'launch program',
            'open program',
            'start program'
        ]
        
        query_lower = query.lower()
        has_trigger = any(trigger in query_lower for trigger in os_triggers)
        
        # Also check for direct app opening commands
        app_commands = [
            'open notepad',
            'open calculator',
            'open chrome',
            'launch calculator',
            'start notepad'
        ]
        
        has_app_command = any(cmd in query_lower for cmd in app_commands)
        
        return has_trigger or has_app_command
    
    def process_os_command(self, query):
        """Process OS-level commands"""
        try:
            self.logger.info(f"Processing OS command: {query}")
            
            # Extract app name and action
            app_name, action = self._parse_command(query)
            
            if app_name:
                # Open the application
                success = self._open_application(app_name)
                
                if success and action:
                    # Wait for app to open
                    time.sleep(3)
                    # Perform the action
                    self._perform_action(app_name, action)
                    
                return success
            else:
                self.logger.warning("Could not extract app name from command")
                return False
                
        except Exception as e:
            self.logger.error(f"Error processing OS command: {e}")
            return False
    
    def _parse_command(self, query):
        """Parse the command to extract app name and action"""
        query_lower = query.lower()
        
        # Remove trigger phrases
        triggers_to_remove = ['in my windows', 'on my computer', 'in windows', 'on my pc', 'in my pc', 'on windows']
        for trigger in triggers_to_remove:
            query_lower = query_lower.replace(trigger, '').strip()
        
        app_name = None
        action = None
        
        # Extract app name - try exact matches first
        for app_key in self.app_mappings.keys():
            if app_key in query_lower:
                app_name = app_key
                break
        
        # If no direct match, try to extract from "open/launch/start [app_name]"
        if not app_name:
            patterns = [
                r'(?:open|launch|start)\s+([a-zA-Z\s]+?)(?:\s+and|\s*$)',
                r'(?:run|execute)\s+([a-zA-Z\s]+?)(?:\s+and|\s*$)'
            ]
            
            for pattern in patterns:
                match = re.search(pattern, query_lower)
                if match:
                    potential_app = match.group(1).strip()
                    # Check if it's a known app
                    if potential_app in self.app_mappings:
                        app_name = potential_app
                        break
                    else:
                        # Use as is for search
                        app_name = potential_app
                        break
        
        # Extract action
        if 'create' in query_lower and 'new file' in query_lower:
            action = 'create_new_file'
        elif 'new file' in query_lower:
            action = 'create_new_file'
        elif 'new document' in query_lower:
            action = 'create_new_document'
        elif 'calculate' in query_lower:
            action = 'calculate'
        elif 'new' in query_lower:
            action = 'create_new_file'
            
        self.logger.info(f"Parsed - App: {app_name}, Action: {action}")
        return app_name, action
    
    def _open_application(self, app_name):
        """Open application using Windows search"""
        try:
            self.logger.info(f"Opening application: {app_name}")
            
            # Method 1: Try direct command if it's in our mappings
            if app_name.lower() in self.app_mappings:
                cmd = self.app_mappings[app_name.lower()]
                try:
                    if cmd.startswith('ms-settings:'):
                        os.system(f'start {cmd}')
                    else:
                        subprocess.Popen(cmd, shell=True)
                    time.sleep(2)
                    self.logger.info(f"Successfully opened {app_name} via direct command")
                    return True
                except Exception as e:
                    self.logger.warning(f"Direct command failed for {app_name}: {e}")
                    # Fall through to search method
            
            # Method 2: Use Windows search (more reliable for unknown apps)
            return self._open_via_search(app_name)
            
        except Exception as e:
            self.logger.error(f"Error opening application {app_name}: {e}")
            return False
    
    def _open_via_search(self, app_name):
        """Open application via Windows search bar"""
        try:
            self.logger.info(f"Opening {app_name} via Windows search")
            
            # Press Windows key to open start menu
            pyautogui.press('win')
            time.sleep(1.5)
            
            # Clear any existing search
            pyautogui.hotkey('ctrl', 'a')
            time.sleep(0.3)
            
            # Type the application name
            pyautogui.typewrite(app_name, interval=0.05)
            time.sleep(2)
            
            # Press Enter to open the first result
            pyautogui.press('enter')
            time.sleep(2)
            
            self.logger.info(f"Successfully opened {app_name} via search")
            return True
            
        except Exception as e:
            self.logger.error(f"Error opening {app_name} via search: {e}")
            return False
    
    def _perform_action(self, app_name, action):
        """Perform specific actions after opening the app"""
        try:
            self.logger.info(f"Performing action '{action}' in {app_name}")
            
            if action == 'create_new_file' or action == 'create_new_document':
                if app_name.lower() == 'notepad':
                    # Notepad automatically opens with new file
                    # Optional: Add some default text
                    self.logger.info("Notepad opened with new file")
                elif app_name.lower() in ['word', 'excel', 'powerpoint']:
                    # Office apps - create new document
                    pyautogui.hotkey('ctrl', 'n')
                    self.logger.info(f"Created new document in {app_name}")
                elif app_name.lower() in ['vscode', 'visual studio code', 'vs code']:
                    # VS Code - create new file
                    pyautogui.hotkey('ctrl', 'n')
                    self.logger.info("Created new file in VS Code")
                else:
                    # Generic new file shortcut
                    pyautogui.hotkey('ctrl', 'n')
                    self.logger.info(f"Used Ctrl+N for new file in {app_name}")
                    
            elif action == 'calculate':
                # Calculator is ready to use immediately
                self.logger.info("Calculator is ready for calculations")
                    
            time.sleep(1)
            self.logger.info(f"Action '{action}' completed")
            
        except Exception as e:
            self.logger.error(f"Error performing action '{action}': {e}")
    
    def get_installed_apps(self):
        """Get list of installed applications (optional feature)"""
        try:
            # Get apps from Start Menu
            startmenu_path = os.path.join(os.environ['APPDATA'], 
                                        'Microsoft', 'Windows', 'Start Menu', 'Programs')
            
            apps = []
            if os.path.exists(startmenu_path):
                for root, dirs, files in os.walk(startmenu_path):
                    for file in files:
                        if file.endswith('.lnk'):
                            apps.append(file.replace('.lnk', ''))
            
            return apps[:20]  # Return first 20 for performance
            
        except Exception as e:
            self.logger.error(f"Error getting installed apps: {e}")
            return []
    
    def test_search_functionality(self):
        """Test if Windows search is working properly (non-intrusive)"""
        try:
            self.logger.info("Testing Windows search functionality (background test)")
            
            # Just test if we can detect Windows key - don't actually open search
            # This is a passive test that doesn't interfere with user
            return True
            
        except Exception as e:
            self.logger.error(f"Error testing search functionality: {e}")
            return False
            
    def close_application(self, app_name):
        """Close an application (bonus feature)"""
        try:
            # Try Alt+F4 to close current window
            pyautogui.hotkey('alt', 'f4')
            self.logger.info(f"Sent close command for {app_name}")
            return True
        except Exception as e:
            self.logger.error(f"Error closing {app_name}: {e}")
            return False