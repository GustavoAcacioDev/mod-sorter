"""Configuration settings for the Minecraft Mod Organizer."""

from dataclasses import dataclass
from typing import Dict, List
import os

@dataclass
class APIConfig:
    """API configuration settings."""
    modrinth_base_url: str = "https://api.modrinth.com/v2"
    curseforge_base_url: str = "https://api.curseforge.com/v1"
    curseforge_api_key: str = "$2a$10$bL4bIL5pUWqfcO7KQtnMReakwtfHbNKh6v1uTpKlzhwoueEJQnPnm"
    request_timeout: int = 15
    rate_limit_delay: float = 0.15
    max_retries: int = 3

@dataclass
class OrganizerConfig:
    """Main organizer configuration."""
    folder_names: Dict[str, str] = None
    search_similarity_threshold: float = 0.7
    relevance_score_threshold: int = 60
    chunk_size: int = 4096
    cache_enabled: bool = True
    
    def __post_init__(self):
        if self.folder_names is None:
            self.folder_names = {
                'client': 'client',
                'server': 'server', 
                'both': 'both',
                'unknown': 'unknown'
            }

# Known mod mappings for better search results
KNOWN_MODS: Dict[str, str] = {
    'cataclysm': 'l_enders_cataclysm',
    'alexsmobs': 'alexs-mobs',
    'alexscaves': 'alexs-caves', 
    'betternether': 'better-nether',
    'betterend': 'better-end',
    'ferritecore': 'ferrite-core',
    'lithium': 'lithium',
    'sodium': 'sodium',
    'iris': 'iris',
    'modernfix': 'modernfix',
    'entityculling': 'entityculling',
    'immediatelyfast': 'immediatelyfast',
    'enhancedblockentities': 'enhanced-block-entities',
    'dynamicfps': 'dynamic-fps',
    'c2me': 'c2me-fabric',
    'servercore': 'servercore',
    'memoryleakfix': 'memoryleakfix',
    'create': 'create-fabric',
    'origins': 'origins',
    'waystones': 'waystones',
    'jade': 'jade',
    'emi': 'emi',
    'modmenu': 'modmenu',
    'geckolib': 'geckolib',
    'citadel': 'citadel',
    'moonlight': 'moonlight',
    'architectury': 'architectury-api',
    'clothconfig': 'cloth-config',
    'balm': 'balm',
    'yungs': 'yungs-api'
}

# Skip words for keyword extraction
SKIP_WORDS: set = {
    'fabric', 'forge', 'mod', 'api', 'lib', 'core', 'the', 'and', 
    'or', 'of', 'for', 'with', 'mc', 'v', 'ver', 'version', 'build'
}

# Prefixes to remove from mod names
REMOVABLE_PREFIXES: List[str] = [
    'l_', 'better_', 'improved_', 'enhanced_', 'extra_', 'more_', 'yungs_'
]