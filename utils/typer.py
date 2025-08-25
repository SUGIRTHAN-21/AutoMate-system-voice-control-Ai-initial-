import pyautogui
import time
import random
from utils.storage import load_config

class HumanTyper:
    def __init__(self):
        self.config = load_config()
        
        # Handle different config structures gracefully
        try:
            if 'browser' in self.config and 'typing_speed' in self.config['browser']:
                self.base_speed = self.config['browser']['typing_speed']
            elif 'automation_settings' in self.config and 'typing_interval' in self.config['automation_settings']:
                self.base_speed = self.config['automation_settings']['typing_interval']
            else:
                self.base_speed = 0.03  # Default fallback
        except Exception:
            self.base_speed = 0.03  # Safe fallback
        
    def type_text(self, text):
        try:
            # Ensure pyautogui failsafe is enabled
            pyautogui.FAILSAFE = True
            
            # Use typewrite with interval for more reliable typing
            pyautogui.typewrite(text, interval=self.base_speed)
            
        except Exception as e:
            print(f"Error typing text: {e}")
            # Fallback method: try with default interval
            try:
                pyautogui.typewrite(text, interval=0.05)
            except Exception as e2:
                print(f"Fallback typing failed: {e2}")
                # Last resort: try character by character
                try:
                    for char in text:
                        pyautogui.typewrite(char)
                        time.sleep(0.05)
                except Exception as e3:
                    print(f"Character-by-character typing failed: {e3}")
                
    def type_text_fast(self, text):
        """Alternative method for faster typing"""
        try:
            pyautogui.typewrite(text, interval=0.02)
        except Exception as e:
            print(f"Fast typing failed: {e}")
            # Fallback to regular typing
            self.type_text(text)
            
    def type_text_slow(self, text):
        """Alternative method for slower, more human-like typing"""
        try:
            for char in text:
                pyautogui.typewrite(char)
                # Add random variation to make it more human-like
                delay = self.base_speed + random.uniform(-0.01, 0.02)
                time.sleep(max(0.01, delay))
        except Exception as e:
            print(f"Slow typing failed: {e}")
            # Fallback to regular typing
            self.type_text(text)
            
    def clear_input(self):
        """Clear current input field"""
        try:
            pyautogui.hotkey('ctrl', 'a')  # Select all
            time.sleep(0.1)
            pyautogui.press('delete')  # Delete
            time.sleep(0.1)
        except Exception as e:
            print(f"Error clearing input: {e}")
            
    def paste_text(self, text):
        """Alternative method using clipboard (faster for long text)"""
        try:
            import pyperclip
            pyperclip.copy(text)
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(0.2)
        except ImportError:
            print("pyperclip not available, falling back to typing")
            self.type_text(text)
        except Exception as e:
            print(f"Paste failed: {e}")
            self.type_text(text)
            
    def type_with_enter(self, text):
        """Type text and press enter"""
        self.type_text(text)
        time.sleep(0.2)
        pyautogui.press('enter')
        
    def test_typing(self):
        """Test typing functionality"""
        try:
            print("Testing typing functionality...")
            print("Click somewhere you can type, you have 5 seconds...")
            time.sleep(5)
            self.type_text("Test typing - this is a test message")
            print("Typing test completed!")
            return True
        except Exception as e:
            print(f"Typing test failed: {e}")
            return False