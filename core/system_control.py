import os
import webbrowser
import pyautogui
import psutil
import subprocess
import re
from datetime import datetime
from typing import Dict, Any, Optional

class SystemController:
    """System automation - Donna controls the computer"""
    
    def __init__(self):
        self.commands = {
            "open": self.open_app,
            "search": self.web_search,
            "type": self.type_text,
            "screenshot": self.screenshot,
            "volume": self.set_volume,
            "brightness": self.set_brightness,
            "system": self.system_info,
            "lock": self.lock_pc,
            "click": self.click,
        }
        
    def parse_command(self, text: str) -> Optional[Dict[str, Any]]:
        """Parse natural language for system commands"""
        text_lower = text.lower()
        
        if "open" in text_lower and any(x in text_lower for x in ["app", "application", "program", "browser", "chrome", "spotify", "code"]):
            app = text_lower.split("open")[-1].strip()
            return {"command": "open", "params": {"app": app}}
            
        if any(x in text_lower for x in ["search", "google", "look up", "find"]):
            query = text_lower
            for prefix in ["search for", "search", "google", "look up", "find"]:
                query = query.replace(prefix, "")
            return {"command": "search", "params": {"query": query.strip()}}
            
        if "screenshot" in text_lower or "screen shot" in text_lower:
            return {"command": "screenshot", "params": {}}
            
        if "type" in text_lower or "write" in text_lower:
            text_to_type = text_lower.split("type")[-1].strip()
            return {"command": "type", "params": {"text": text_to_type}}
            
        if "volume" in text_lower:
            nums = re.findall(r'\d+', text_lower)
            if nums:
                return {"command": "volume", "params": {"level": int(nums[0])}}
                
        if "brightness" in text_lower:
            nums = re.findall(r'\d+', text_lower)
            if nums:
                return {"command": "brightness", "params": {"level": int(nums[0])}}
                
        return None
        
    def execute(self, cmd: Dict[str, Any]) -> str:
        """Execute parsed command"""
        try:
            func = self.commands.get(cmd["command"])
            if func:
                return func(**cmd["params"])
            return "Command not recognized."
        except Exception as e:
            return f"Failed to execute: {str(e)}"
            
    def open_app(self, app: str) -> str:
        """Open applications"""
        app_map = {
            "chrome": "google chrome",
            "browser": "google chrome",
            "code": "visual studio code",
            "spotify": "spotify",
            "notepad": "notepad",
            "calculator": "calculator"
        }
        
        app_name = app_map.get(app, app)
        
        try:
            if os.name == 'nt':  # Windows
                subprocess.Popen(f'start {app_name}', shell=True)
            elif os.name == 'posix':
                subprocess.Popen(['open', '-a', app_name])
            return f"Opened {app_name}."
        except:
            return f"Couldn't open {app}. Is it installed?"
            
    def web_search(self, query: str) -> str:
        """Search web"""
        url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        webbrowser.open(url)
        return f"Searching Google for '{query}'."
        
    def type_text(self, text: str) -> str:
        """Type text at cursor"""
        pyautogui.typewrite(text, interval=0.01)
        return "Typed the text."
        
    def screenshot(self) -> str:
        """Take screenshot"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}.png"
        pyautogui.screenshot(filename)
        return f"Screenshot saved as {filename}."
        
    def set_volume(self, level: int) -> str:
        """Set system volume"""
        try:
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            volume.SetMasterVolumeLevelScalar(min(max(level, 0), 100) / 100, None)
            return f"Volume set to {level}%."
        except:
            return "Volume control not available on this system."
            
    def set_brightness(self, level: int) -> str:
        """Set screen brightness"""
        try:
            import screen_brightness_control as sbc
            sbc.set_brightness(level)
            return f"Brightness set to {level}%."
        except:
            return "Brightness control not available."
            
    def system_info(self) -> str:
        """Get system stats"""
        cpu = psutil.cpu_percent()
        mem = psutil.virtual_memory()
        battery = psutil.sensors_battery()
        
        info = f"CPU: {cpu}%, Memory: {mem.percent}%"
        if battery:
            info += f", Battery: {battery.percent}%"
        return info
        
    def lock_pc(self) -> str:
        """Lock workstation"""
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return "Workstation locked."
        
    def click(self, x: int = None, y: int = None) -> str:
        """Click mouse"""
        if x is not None and y is not None:
            pyautogui.click(x, y)
        else:
            pyautogui.click()
        return "Clicked."
        
    def close(self):
        """Cleanup"""
        pass
