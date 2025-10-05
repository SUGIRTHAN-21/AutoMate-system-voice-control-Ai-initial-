import json
import time
import webbrowser
import subprocess
import pyautogui
from pathlib import Path

class SearchHandler:
    def __init__(self):
        self.load_config()
        
    def load_config(self):
        current_file = Path(__file__)
        src_folder = current_file.parent.parent
        root_folder = src_folder.parent
        config_path = root_folder / "config.json"
        with open(config_path, 'r') as f:
            self.config = json.load(f)
            
    def search_ai_platforms(self, query):
        urls = self.config['browser']['urls']
        typing_speed = self.config['browser']['typing_speed']
        wait_time = self.config['automation_settings']['wait_between_platforms']
        page_load = self.config['automation_settings']['page_load_timeout']
        
        for idx, platform_url in enumerate(urls):
            try:
                webbrowser.open(platform_url)
                time.sleep(page_load)
                
                platform_name = self.get_platform_name(platform_url)
                coords = self.config['browser']['coordinates'].get(platform_name, [960, 700])
                
                pyautogui.click(coords[0], coords[1])
                time.sleep(1)
                
                pyautogui.typewrite(query, interval=typing_speed)
                time.sleep(0.5)
                
                pyautogui.press('enter')
                
                if idx < len(urls) - 1:
                    time.sleep(wait_time)
                    
            except Exception as e:
                print(f"Error with {platform_url}: {e}")
                continue
                
    def get_platform_name(self, url):
        if 'chatgpt' in url.lower():
            return 'chatgpt'
        elif 'claude' in url.lower():
            return 'claude'
        elif 'grok' in url.lower():
            return 'grok'
        return 'unknown'
        
    def open_application(self, app_name):
        common_apps = self.config['os_automation']['common_apps']
        
        if app_name.lower() in common_apps:
            command = common_apps[app_name.lower()]
            try:
                subprocess.Popen(command, shell=True)
                return
            except Exception as e:
                print(f"Failed to open {app_name} directly: {e}")
        
        try:
            pyautogui.press('win')
            time.sleep(0.8)
            
            pyautogui.typewrite(app_name, interval=0.05)
            time.sleep(self.config['automation_settings']['search_wait_time'])
            
            pyautogui.press('enter')
            
        except Exception as e:
            print(f"Failed to open {app_name} via search: {e}")