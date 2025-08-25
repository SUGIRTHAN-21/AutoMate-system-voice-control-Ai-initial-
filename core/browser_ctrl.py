import pyautogui
import time
import subprocess
import webbrowser
from utils.storage import load_config
from utils.logger_cfg import setup_logger
from utils.typer import HumanTyper

class BrowserController:
    def __init__(self):
        self.config = load_config()
        self.logger = setup_logger(__name__)
        self.typer = HumanTyper()
        
        # Handle missing browser config gracefully
        if 'browser' not in self.config:
            self.urls = [
                "https://chatgpt.com",
                "https://claude.ai", 
                "https://grok.com/"
            ]
        else:
            self.urls = self.config['browser'].get('urls', [
                "https://chatgpt.com",
                "https://claude.ai",
                "https://grok.com"
            ])
        
    def search_all_sites(self, query):
        for url in self.urls:
            self.open_and_search(url, query)
            time.sleep(2)
            
    def open_and_search(self, url, query):
        try:
            self.logger.info(f"Opening {url}")
            webbrowser.open_new_tab(url)
            
            # Wait for page to load
            wait_time = self.config.get('automation_settings', {}).get('page_load_timeout', 8)
            time.sleep(wait_time)
            
            if "openai.com" in url or "chatgpt.com" in url:
                self.search_chatgpt(query)
            elif "claude.ai" in url:
                self.search_claude(query)
            elif "grok.com" in url:
                self.search_deepseek(query)
                
        except Exception as e:
            self.logger.error(f"Error opening {url}: {e}")
            
    def search_chatgpt(self, query):
        self.logger.info("Typing in ChatGPT")
        self._click_and_type(960, 700, query)
        
    def search_claude(self, query):
        self.logger.info("Typing in Claude")
        self._click_and_type(960, 700, query)
        
    def search_deepseek(self, query):
        self.logger.info("Typing in grok")
        self._click_and_type(960, 700, query)
        
    def _click_and_type(self, x, y, query):
        """Helper method to click and type"""
        try:
            # Click on input field
            pyautogui.click(x, y)
            time.sleep(1)
            
            # Clear any existing text
            pyautogui.hotkey('ctrl', 'a')
            time.sleep(0.2)
            
            # Type the query
            self.typer.type_text(query)
            time.sleep(0.5)
            
            # Press enter
            pyautogui.press('enter')
            self.logger.info(f"Successfully sent query: {query}")
            
        except Exception as e:
            self.logger.error(f"Error in click and type: {e}")
            # Fallback: try direct typing
            try:
                pyautogui.typewrite(query)
                pyautogui.press('enter')
            except Exception as e2:
                self.logger.error(f"Fallback typing failed: {e2}")