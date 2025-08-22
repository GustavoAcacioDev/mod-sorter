"""API client implementations for Modrinth and CurseForge."""

import asyncio
import aiohttp
from typing import Optional, Dict, Any, List
from urllib.parse import quote

from config import APIConfig
from utils import TextUtils, RateLimiter, Logger


class ModInfo:
    """Data class for mod information."""
    
    def __init__(self, data: Dict[str, Any], source: str):
        self.source = source
        self.data = data
        
        # Normalize data from different sources
        if source == "modrinth":
            self.name = data.get('title', 'Unknown')
            self.slug = data.get('slug', 'unknown')
            self.description = data.get('description', '')
            self.downloads = data.get('downloads', 0)
            self.client_side = data.get('client_side', 'required')
            self.server_side = data.get('server_side', 'required')
        elif source == "curseforge":
            self.name = data.get('name', 'Unknown')
            self.slug = data.get('slug', 'unknown')
            self.description = data.get('summary', '')
            self.downloads = data.get('downloadCount', 0)
            self.client_side = 'unknown'
            self.server_side = 'unknown'
        else:
            self.name = 'Unknown'
            self.slug = 'unknown'
            self.description = ''
            self.downloads = 0
            self.client_side = 'unknown'
            self.server_side = 'unknown'
    
    def determine_side(self) -> str:
        """Determine if mod is client, server, or both."""
        if self.source == "modrinth":
            client = self.client_side.lower()
            server = self.server_side.lower()
            
            if client == 'required' and server == 'unsupported':
                return 'client'
            elif client == 'unsupported' and server == 'required':
                return 'server'
            elif client == 'optional' and server == 'unsupported':
                return 'client'
            elif client == 'unsupported' and server == 'optional':
                return 'server'
            else:
                return 'both'
        
        elif self.source == "curseforge":
            # Basic category-based detection for CurseForge
            categories = [cat.get('name', '').lower() for cat in self.data.get('categories', [])]
            
            client_cats = {'client', 'gui', 'cosmetic', 'minimap', 'utility'}
            server_cats = {'server utility', 'performance', 'optimization'}
            
            has_client = any(cat in client_cats for cat in categories)
            has_server = any(cat in server_cats for cat in categories)
            
            if has_client and not has_server:
                return 'client'
            elif has_server and not has_client:
                return 'server'
        
        return 'both'  # Default to both if uncertain


class ModrinthClient:
    """Modrinth API client."""
    
    def __init__(self, config: APIConfig, logger: Logger):
        self.config = config
        self.logger = logger
        self.rate_limiter = RateLimiter(config.rate_limit_delay)
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=self.config.request_timeout),
            headers={
                'User-Agent': 'ModOrganizer/3.0 (alexangoga@gmail.com)',
                'Accept': 'application/json'
            }
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def search_by_hash(self, file_hash: str) -> Optional[ModInfo]:
        """Search mod by SHA1 hash."""
        try:
            self.rate_limiter.wait()
            url = f"{self.config.modrinth_base_url}/version_file/{file_hash}"
            
            self.logger.debug(f"Searching by hash: {file_hash}")
            
            async with self.session.get(url) as response:
                if response.status == 200:
                    version_data = await response.json()
                    project_id = version_data.get('project_id')
                    
                    if project_id:
                        return await self._get_project_info(project_id)
                
                self.logger.debug(f"Hash search failed: {response.status}")
                return None
                
        except Exception as e:
            self.logger.debug(f"Hash search error: {e}")
            return None
    
    async def search_by_query(self, keywords: List[str]) -> Optional[ModInfo]:
        """Search mod by keywords."""
        best_result = None
        best_score = 0
        
        for keyword in keywords:
            # Try direct slug search first
            result = await self._search_direct(keyword)
            if result:
                return result
            
            # Try query search
            result, score = await self._search_query(keyword)
            if score > best_score:
                best_score = score
                best_result = result
        
        if best_result and best_score >= self.config.organizer_config.relevance_score_threshold:
            return best_result
        
        return None
    
    async def _search_direct(self, keyword: str) -> Optional[ModInfo]:
        """Direct project search by slug."""
        try:
            self.rate_limiter.wait()
            url = f"{self.config.modrinth_base_url}/project/{quote(keyword)}"
            
            async with self.session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    self.logger.debug(f"Direct match found: {data.get('title')}")
                    return ModInfo(data, 'modrinth')
                
        except Exception as e:
            self.logger.debug(f"Direct search error for '{keyword}': {e}")
        
        return None
    
    async def _search_query(self, keyword: str) -> tuple[Optional[ModInfo], int]:
        """Query search with scoring."""
        try:
            self.rate_limiter.wait()
            url = f"{self.config.modrinth_base_url}/search"
            params = {
                'query': keyword,
                'facets': '["categories:fabric"]',
                'limit': 10,
                'index': 'relevance'
            }
            
            async with self.session.get(url, params=params) as response:
                if response.status != 200:
                    return None, 0
                
                data = await response.json()
                hits = data.get('hits', [])
                
                best_hit = None
                best_score = 0
                
                for hit in hits:
                    score = self._calculate_score(keyword, hit)
                    if score > best_score:
                        best_score = score
                        best_hit = hit
                
                if best_hit:
                    return ModInfo(best_hit, 'modrinth'), best_score
                
        except Exception as e:
            self.logger.debug(f"Query search error for '{keyword}': {e}")
        
        return None, 0
    
    async def _get_project_info(self, project_id: str) -> Optional[ModInfo]:
        """Get project information by ID."""
        try:
            self.rate_limiter.wait()
            url = f"{self.config.modrinth_base_url}/project/{project_id}"
            
            async with self.session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return ModInfo(data, 'modrinth')
        
        except Exception as e:
            self.logger.debug(f"Project info error: {e}")
        
        return None
    
    def _calculate_score(self, search_term: str, mod_data: Dict[str, Any]) -> int:
        """Calculate relevance score for search result."""
        slug = mod_data.get('slug', '').lower()
        title = mod_data.get('title', '').lower()
        downloads = mod_data.get('downloads', 0)
        
        search_lower = search_term.lower()
        score = 0
        
        # Similarity scoring
        slug_sim = TextUtils.calculate_similarity(search_lower, slug)
        title_sim = TextUtils.calculate_similarity(search_lower, title)
        
        if slug_sim >= 0.9:
            score += 100
        elif slug_sim >= 0.7:
            score += 80
        elif slug_sim >= 0.5:
            score += 60
        
        if title_sim >= 0.9:
            score += 90
        elif title_sim >= 0.7:
            score += 70
        elif title_sim >= 0.5:
            score += 50
        
        # Exact matches
        if search_lower == slug or search_lower in slug:
            score += 80
        if search_lower == title or search_lower in title:
            score += 70
        
        # Popularity bonus
        if downloads > 10_000_000:
            score += 15
        elif downloads > 1_000_000:
            score += 10
        elif downloads > 100_000:
            score += 5
        
        return score


class CurseForgeClient:
    """CurseForge API client."""
    
    def __init__(self, config: APIConfig, logger: Logger):
        self.config = config
        self.logger = logger
        self.rate_limiter = RateLimiter(config.rate_limit_delay)
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=self.config.request_timeout),
            headers={
                'User-Agent': 'ModOrganizer/3.0 (alexangoga@gmail.com)',
                'Accept': 'application/json',
                'x-api-key': self.config.curseforge_api_key
            }
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def search_by_keywords(self, keywords: List[str]) -> Optional[ModInfo]:
        """Search mod by keywords on CurseForge."""
        for keyword in keywords:
            try:
                self.rate_limiter.wait()
                url = f"{self.config.curseforge_base_url}/mods/search"
                params = {
                    'gameId': 432,  # Minecraft
                    'modLoaderType': 4,  # Fabric
                    'searchFilter': keyword,
                    'pageSize': 10,
                    'sortField': 6,  # Popularity
                    'sortOrder': 'desc'
                }
                
                async with self.session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        mods = data.get('data', [])
                        
                        for mod in mods:
                            name = mod.get('name', '').lower()
                            slug = mod.get('slug', '').lower()
                            
                            # Check similarity
                            max_similarity = max(
                                TextUtils.calculate_similarity(keyword.lower(), name),
                                TextUtils.calculate_similarity(keyword.lower(), slug)
                            )
                            
                            if max_similarity >= 0.7:
                                self.logger.debug(f"CurseForge match: {mod.get('name')} (similarity: {max_similarity:.2f})")
                                return ModInfo(mod, 'curseforge')
            
            except Exception as e:
                self.logger.debug(f"CurseForge search error for '{keyword}': {e}")
        
        return None