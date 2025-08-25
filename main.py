import sys
import threading
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt, QTimer
from utils.logger_cfg import setup_logger

def main():
    print("Starting  AI Assistant...")
    logger = setup_logger(__name__)
    
    try:
        app = QApplication(sys.argv)
        app.setAttribute(Qt.AA_DisableWindowContextHelpButton)
        
        print("Creating controller...")
        from core.app_controller import AppController
        controller = AppController()
        
        # Disable system tests during startup to avoid opening search bar
        # print("Testing systems...")
        # try:
        #     test_results = controller.command_processor.test_all_systems()
        #     logger.info(f"System tests: {test_results}")
        #     print("✅ System tests completed")
        # except Exception as e:
        #     logger.warning(f"System test failed: {e}")
        #     print(f"⚠️ System test warning: {e}")
        print("Skipping system tests to avoid opening search bar")
        
        print("Starting controller...")
        controller.start()
        
        # Add periodic status updates
        timer = QTimer()
        timer.timeout.connect(lambda: logger.info("Application running normally"))
        timer.start(30000)  # Status update every 30 seconds
        
        print("=" * 50)
        print("🤖 AI Assistant Ready!")
        print("=" * 50)
        print("Features available:")
        print("👤 Face Recognition - Show your face to activate")
        print("🎤 Voice Commands - Speak naturally")
        print("🌐 AI Platforms - Ask questions (ChatGPT, Claude, DeepSeek)")
        print("🖥️ OS Control - Say 'In my windows open [app]'")
        print("=" * 50)
        print("Example commands:")
        print("• 'What is machine learning?'")
        print("• 'How to make a website?'") 
        print("• 'In my windows open notepad and create a new file'")
        print("• 'In my windows open calculator'")
        print("• 'In my windows launch chrome'")
        print("=" * 50)
        print("Entering event loop...")
        
        # Graceful shutdown handling
        def shutdown_handler():
            print("Shutting down gracefully...")
            controller.stop()
            app.quit()
        
        app.aboutToQuit.connect(shutdown_handler)
        
        sys.exit(app.exec_())
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("Make sure all required packages are installed:")
        print("pip install PyQt5 opencv-python pyautogui")
        sys.exit(1)
       
    except Exception as e:
        print(f"❌ Critical Error: {e}")
        logger.error(f"Critical error in main: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()