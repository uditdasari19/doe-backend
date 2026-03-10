import re
import logging

def setup_logging():
    """Configure logging for the application"""
    logger = logging.getLogger("browser_automation")
    logger.setLevel(logging.INFO)
    
    # Create console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
    # Create formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(formatter)
    
    # Add handler to logger
    logger.addHandler(console_handler)
    
    return logger

def extract_https_urls(text):
    """Extract HTTPS URLs from text content"""
    # This regex pattern matches URLs starting with https://
    pattern = r'https://[^\s<>"\'()]+(?:\([^\s<>"\'()]*\)[^\s<>"\'()]*)*'
    
    # Find all matches in the text
    urls = re.findall(pattern, text)
    
    return urls

def get_file_extension(filename):
    """Get the extension of a file"""
    import os
    _, extension = os.path.splitext(filename)
    return extension.lower()

def generate_safe_filename(url, max_length=100):
    """Generate a safe filename from a URL"""
    # Replace special characters
    safe_name = url.replace("://", "_").replace("/", "_").replace("?", "_").replace("&", "_")
    
    # Truncate if too long
    if len(safe_name) > max_length:
        safe_name = safe_name[:max_length]
        
    return safe_name