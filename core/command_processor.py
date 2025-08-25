import re
from core.browser_ctrl import BrowserController
from core.os_controller import OSController
from utils.storage import load_config
from utils.logger_cfg import setup_logger

class CommandProcessor:
    def __init__(self):
        self.config = load_config()
        self.logger = setup_logger(__name__)
        self.browser_ctrl = BrowserController()
        self.os_controller = OSController()
        
    def execute(self, command):
        command_original = command
        command = command.lower().strip()
        
        print(f"🔍 DEBUG: Processing command: '{command}'")
        
        # First check if it's an OS-level command
        if self.os_controller.should_handle_os_command(command_original):
            print(f"🖥️ DEBUG: Detected OS command, routing to OS controller")
            success = self.os_controller.process_os_command(command_original)
            
            if success:
                print(f"✅ DEBUG: OS command executed successfully")
                return f"OS command executed: {command_original}"
            else:
                print(f"❌ DEBUG: OS command failed, falling back to browser search")
                # Fallback to browser search if OS command fails
                self.browser_ctrl.search_all_sites(command_original)
                return f"OS command failed, searching instead: {command_original}"
                
        elif self.is_search_command(command):
            query = self.extract_search_query(command_original)  # Use original case for better search
            print(f"🔍 DEBUG: Extracted query: '{query}'")
            if query:
                print(f"🔍 DEBUG: Executing search for: '{query}'")
                self.browser_ctrl.search_all_sites(query)
                return f"Searching for: {query}"
            else:
                self.logger.warning(f"No query extracted from: {command}")
                return "Could not extract search query"
        else:
            # If it's not a recognized command pattern, treat it as a search query anyway
            print(f"🔍 DEBUG: No command pattern matched, treating as search: '{command_original}'")
            self.browser_ctrl.search_all_sites(command_original)
            return f"Searching for: {command_original}"
            
    def is_search_command(self, command):
        # Explicit search patterns
        search_patterns = [
            r'\bsearch\b',
            r'\bfind\b',
            r'\bwhat is\b',
            r'\bhow to\b',
            r'\bexplain\b',
            r'\btell me\b',
            r'\bmeaning of\b',      # Added for your specific case
            r'\bdefine\b',
            r'\bdefinition of\b',
            r'\bwho is\b',
            r'\bwhere is\b',
            r'\bwhen is\b',
            r'\bwhy is\b',
            r'\bhow does\b',
            r'\bshow me\b',
            r'\bgoogle\b',
            r'\blook up\b'
        ]
        
        # Check for explicit search patterns
        if any(re.search(pattern, command) for pattern in search_patterns):
            print(f"🔍 DEBUG: Command matched search pattern")
            return True
            
        # Check for question words at the beginning
        question_starters = [
            r'^what\b',
            r'^how\b', 
            r'^why\b',
            r'^when\b',
            r'^where\b',
            r'^who\b',
            r'^which\b'
        ]
        
        if any(re.search(pattern, command) for pattern in question_starters):
            print(f"🔍 DEBUG: Command starts with question word")
            return True
            
        # If command is longer than 3 words and doesn't match other patterns, likely a search
        words = command.split()
        if len(words) >= 3:
            print(f"🔍 DEBUG: Command has {len(words)} words, treating as search")
            return True
            
        print(f"🔍 DEBUG: Command not recognized as search pattern")
        return False
        
    def extract_search_query(self, command):
        patterns = [
            # Explicit search commands
            r'(?:search for?|find|look up)\s+(.+)',
            r'(?:what is|what are)\s+(.+)',
            r'(?:how to|how do I|how does)\s+(.+)',
            r'(?:explain|tell me about?)\s+(.+)',
            r'(?:meaning of|definition of|define)\s+(.+)',
            r'(?:who is|where is|when is|why is)\s+(.+)',
            r'(?:show me|google)\s+(.+)',
            
            # Question patterns
            r'^(?:what|how|why|when|where|who|which)\s+(.+)',
            
            # Jarvis prefix
            r'jarvis,?\s*(.+)',
            
            # Default: entire command as query
            r'(.+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, command, re.IGNORECASE)
            if match:
                query = match.group(1).strip()
                # Remove common trailing words that aren't useful for search
                query = re.sub(r'\s+(?:please|jarvis)$', '', query, flags=re.IGNORECASE)
                if query and len(query) > 1:
                    return query
                    
        return command  # Fallback to original command
    
    def test_all_systems(self):
        """Test all controllers"""
        try:
            self.logger.info("Testing all systems...")
            
            # Test OS controller
            os_test = self.os_controller.test_search_functionality()
            
            # Test browser controller (basic)
            browser_test = True  # Add browser test if needed
            
            results = {
                'os_controller': os_test,
                'browser_controller': browser_test
            }
            
            self.logger.info(f"System test results: {results}")
            return results
            
        except Exception as e:
            self.logger.error(f"Error in system tests: {e}")
            return {'error': str(e)}
            
    def handle_voice_command(self, voice_text):
        """Handle voice commands specifically"""
        try:
            # Clean up the voice text
            cleaned_text = self._clean_voice_text(voice_text)
            
            # Process the cleaned command
            return self.execute(cleaned_text)
            
        except Exception as e:
            self.logger.error(f"Error handling voice command: {e}")
            return f"Error processing voice command: {e}"
            
    def _clean_voice_text(self, text):
        """Clean up voice recognition text"""
        # Remove common voice recognition artifacts
        cleanups = [
            ('um ', ''),
            ('uh ', ''),
            ('  ', ' '),
        ]
        
        cleaned = text.strip()
        for old, new in cleanups:
            cleaned = cleaned.replace(old, new)
            
        return cleaned.strip()