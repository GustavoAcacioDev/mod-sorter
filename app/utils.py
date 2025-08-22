"""Utility functions for the Minecraft Mod Organizer."""

import re
import hashlib
import time
from pathlib import Path
from typing import List, Optional, Tuple
from difflib import SequenceMatcher

from config import SKIP_WORDS, REMOVABLE_PREFIXES, KNOWN_MODS


class FileUtils:
    """File-related utility functions."""
    
    @staticmethod
    def calculate_sha1(file_path: Path, chunk_size: int = 4096) -> Optional[str]:
        """Calculate SHA1 hash of a file."""
        try:
            sha1_hash = hashlib.sha1()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(chunk_size), b""):
                    sha1_hash.update(chunk)
            return sha1_hash.hexdigest()
        except Exception:
            return None

    @staticmethod
    def is_jar_file(file_path: Path) -> bool:
        """Check if file is a JAR file."""
        return file_path.suffix.lower() == '.jar' and file_path.is_file()


class TextUtils:
    """Text processing utility functions."""
    
    @staticmethod
    def extract_keywords(filename: str) -> List[str]:
        """Extract search keywords from mod filename."""
        base_name = filename.lower().replace('.jar', '')
        keywords = []
        
        # Clean base name
        clean_name = TextUtils._clean_filename(base_name)
        keywords.append(clean_name)
        
        # Remove common prefixes
        for prefix in REMOVABLE_PREFIXES:
            if clean_name.startswith(prefix):
                without_prefix = clean_name[len(prefix):]
                if len(without_prefix) > 2:
                    keywords.append(without_prefix)
        
        # Extract important words
        words = re.split(r'[-_\s]+', clean_name)
        important_words = [
            word for word in words 
            if TextUtils._is_important_word(word)
        ]
        keywords.extend(important_words)
        
        # Add word combinations
        if len(important_words) >= 2:
            keywords.extend([
                ' '.join(important_words[:2]),
                '_'.join(important_words[:2]),
                '-'.join(important_words[:2])
            ])
        
        # Check known mod mappings
        for known_key, known_slug in KNOWN_MODS.items():
            normalized = clean_name.replace('-', '').replace('_', '')
            if known_key in normalized:
                keywords.extend([known_slug, known_key])
        
        # Remove duplicates and short keywords
        return list(dict.fromkeys(
            keyword for keyword in keywords 
            if len(keyword) > 2
        ))
    
    @staticmethod
    def _clean_filename(name: str) -> str:
        """Clean filename from version numbers and common suffixes."""
        patterns = [
            r'[-_]v?\d+\.[\d\.\w\-\+]+$',
            r'[-_](mc|fabric|forge)[\d\.\w\-]*',
            r'\+[\w\d\.\-]+$',
            r'[-_]\d{4}[\d\.\w\-]*',
            r'[-_](alpha|beta|rc)[\d\.\w\-]*',
            r'[-_]build[\d\.\w\-]*'
        ]
        
        for pattern in patterns:
            name = re.sub(pattern, '', name)
        
        return name.strip('-_')
    
    @staticmethod
    def _is_important_word(word: str) -> bool:
        """Check if word is important for searching."""
        return (
            len(word) > 3 and 
            word not in SKIP_WORDS and
            not re.match(r'^\d+$', word) and
            not re.match(r'^v?\d+\.\d+', word)
        )
    
    @staticmethod
    def calculate_similarity(text1: str, text2: str) -> float:
        """Calculate similarity ratio between two strings."""
        return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()


class RateLimiter:
    """Rate limiting utility."""
    
    def __init__(self, delay: float = 0.15):
        self.delay = delay
        self.last_request = 0.0
    
    def wait(self) -> None:
        """Wait if necessary to respect rate limits."""
        current_time = time.time()
        elapsed = current_time - self.last_request
        
        if elapsed < self.delay:
            time.sleep(self.delay - elapsed)
        
        self.last_request = time.time()


class Logger:
    """Simple logging utility."""
    
    def __init__(self, debug: bool = False):
        self.debug_enabled = debug
    
    def debug(self, message: str) -> None:
        """Log debug message."""
        if self.debug_enabled:
            print(f"🐛 DEBUG: {message}")
    
    def info(self, message: str) -> None:
        """Log info message."""
        print(f"ℹ️  {message}")
    
    def success(self, message: str) -> None:
        """Log success message."""
        print(f"✅ {message}")
    
    def warning(self, message: str) -> None:
        """Log warning message."""
        print(f"⚠️  {message}")
    
    def error(self, message: str) -> None:
        """Log error message."""
        print(f"❌ {message}")