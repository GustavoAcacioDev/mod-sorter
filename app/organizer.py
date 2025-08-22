"""Main mod organizer class."""

import asyncio
import json
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from config import APIConfig, OrganizerConfig
from api_clients import ModrinthClient, CurseForgeClient, ModInfo
from utils import FileUtils, TextUtils, Logger


class ModOrganizer:
    """Main mod organizer class."""
    
    def __init__(self, mods_folder: str, debug: bool = False):
        self.mods_folder = Path(mods_folder)
        self.logger = Logger(debug)
        self.api_config = APIConfig()
        self.org_config = OrganizerConfig()
        
        # Create output folders
        self.folders = {}
        for category, name in self.org_config.folder_names.items():
            folder_path = self.mods_folder / name
            folder_path.mkdir(exist_ok=True)
            self.folders[category] = folder_path
        
        # Cache for mod information
        self.cache: Dict[str, ModInfo] = {}
        self.hash_cache: Dict[str, str] = {}
        
        # Statistics
        self.stats = {
            'client': 0, 'server': 0, 'both': 0, 
            'unknown': 0, 'errors': 0
        }
    
    def find_jar_files(self) -> List[Path]:
        """Find all JAR files in the mods folder."""
        return [
            f for f in self.mods_folder.glob("*.jar")
            if FileUtils.is_jar_file(f) and f.parent == self.mods_folder
        ]
    
    async def get_mod_info(self, file_path: Path) -> ModInfo:
        """Get mod information using multiple strategies."""
        filename = file_path.name
        cache_key = filename.lower()
        
        # Check cache first
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        self.logger.info(f"Analyzing: {filename}")
        
        # Strategy 1: Hash-based search (most accurate)
        async with ModrinthClient(self.api_config, self.logger) as modrinth:
            file_hash = FileUtils.calculate_sha1(file_path, self.org_config.chunk_size)
            if file_hash:
                mod_info = await modrinth.search_by_hash(file_hash)
                if mod_info:
                    mod_info.source = 'modrinth (hash)'
                    self.cache[cache_key] = mod_info
                    return mod_info
        
        # Strategy 2: Keyword-based search
        keywords = TextUtils.extract_keywords(filename)
        self.logger.debug(f"Keywords: {keywords}")
        
        # Try Modrinth first
        async with ModrinthClient(self.api_config, self.logger) as modrinth:
            mod_info = await modrinth.search_by_query(keywords)
            if mod_info:
                mod_info.source = 'modrinth (search)'
                self.cache[cache_key] = mod_info
                return mod_info
        
        # Strategy 3: CurseForge fallback
        async with CurseForgeClient(self.api_config, self.logger) as curseforge:
            mod_info = await curseforge.search_by_keywords(keywords)
            if mod_info:
                self.cache[cache_key] = mod_info
                return mod_info
        
        # Strategy 4: Unknown mod
        unknown_info = ModInfo({}, 'none')
        unknown_info.name = filename.replace('.jar', '')
        unknown_info.description = 'Not found in any API'
        self.cache[cache_key] = unknown_info
        return unknown_info
    
    def move_mod(self, file_path: Path, category: str) -> bool:
        """Move mod to appropriate folder."""
        try:
            destination = self.folders[category] / file_path.name
            shutil.move(str(file_path), str(destination))
            return True
        except Exception as e:
            self.logger.error(f"Failed to move {file_path.name}: {e}")
            return False
    
    def save_report(self, results: List[Dict]) -> None:
        """Save detailed organization report."""
        # JSON report
        json_report = self.mods_folder / "organization_report.json"
        report_data = {
            'summary': self.stats,
            'mods': results,
            'config': {
                'api_endpoints': {
                    'modrinth': self.api_config.modrinth_base_url,
                    'curseforge': self.api_config.curseforge_base_url
                },
                'thresholds': {
                    'similarity': self.org_config.search_similarity_threshold,
                    'relevance_score': self.org_config.relevance_score_threshold
                }
            }
        }
        
        with open(json_report, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        # Text report
        txt_report = self.mods_folder / "organization_report.txt"
        with open(txt_report, 'w', encoding='utf-8') as f:
            f.write("MINECRAFT MOD ORGANIZER REPORT\n")
            f.write("=" * 50 + "\n\n")
            
            # Summary
            f.write("SUMMARY:\n")
            f.write("-" * 20 + "\n")
            for category, count in self.stats.items():
                f.write(f"{category.upper()}: {count} mods\n")
            
            total = sum(self.stats.values())
            success_rate = ((self.stats['client'] + self.stats['server'] + self.stats['both']) / total * 100) if total > 0 else 0
            f.write(f"SUCCESS RATE: {success_rate:.1f}%\n\n")
            
            # Detailed listings
            for category in ['client', 'server', 'both', 'unknown']:
                category_mods = [m for m in results if m['category'] == category]
                if category_mods:
                    f.write(f"{category.upper()} MODS ({len(category_mods)}):\n")
                    f.write("-" * 30 + "\n")
                    
                    for mod in category_mods:
                        f.write(f"• {mod['filename']}\n")
                        f.write(f"  Name: {mod['name']}\n")
                        f.write(f"  Source: {mod['source']}\n")
                        if mod.get('downloads', 0) > 0:
                            f.write(f"  Downloads: {mod['downloads']:,}\n")
                        f.write("\n")
                    f.write("\n")
        
        self.logger.success(f"Reports saved: {json_report.name}, {txt_report.name}")
    
    async def organize_mods(self) -> None:
        """Main organization process."""
        self.logger.info("🤖 Minecraft Mod Organizer v3.0")
        self.logger.info("🔥 Hash-based + fuzzy matching + multi-API search")
        self.logger.info(f"📁 Target folder: {self.mods_folder}")
        
        # Find JAR files
        jar_files = self.find_jar_files()
        if not jar_files:
            self.logger.error("No JAR files found!")
            return
        
        self.logger.info(f"📦 Found {len(jar_files)} mods to organize\n")
        
        # Process results
        results = []
        
        # Process each mod
        for i, jar_file in enumerate(jar_files, 1):
            filename = jar_file.name
            print(f"\n[{i}/{len(jar_files)}] {filename}")
            
            try:
                # Get mod information
                mod_info = await self.get_mod_info(jar_file)
                category = mod_info.determine_side()
                
                # Display results
                emoji_map = {
                    'client': '🖥️', 'server': '🖲️', 
                    'both': '🔄', 'unknown': '❓'
                }
                
                print(f"   {emoji_map[category]} {category.upper()}")
                print(f"   📦 {mod_info.name}")
                
                if mod_info.source != 'none':
                    print(f"   🌐 {mod_info.source}")
                    if mod_info.downloads > 0:
                        print(f"   ⬇️ {mod_info.downloads:,} downloads")
                    if mod_info.client_side != 'unknown':
                        print(f"   🖥️ {mod_info.client_side} | 🖲️ {mod_info.server_side}")
                
                # Move file
                if self.move_mod(jar_file, category):
                    self.stats[category] += 1
                    
                    # Add to results
                    results.append({
                        'filename': filename,
                        'category': category,
                        'name': mod_info.name,
                        'source': mod_info.source,
                        'description': mod_info.description[:100] + '...' if len(mod_info.description) > 100 else mod_info.description,
                        'downloads': mod_info.downloads,
                        'client_side': mod_info.client_side,
                        'server_side': mod_info.server_side
                    })
                else:
                    self.stats['errors'] += 1
                    
            except Exception as e:
                self.logger.error(f"Error processing {filename}: {e}")
                self.stats['errors'] += 1
        
        # Final summary
        print("\n" + "=" * 60)
        print("📊 FINAL SUMMARY:")
        for category, count in self.stats.items():
            emoji = {'client': '🖥️', 'server': '🖲️', 'both': '🔄', 'unknown': '❓', 'errors': '❌'}[category]
            print(f"{emoji} {category.capitalize()}: {count} mods")
        
        total = sum(self.stats.values())
        success_rate = ((self.stats['client'] + self.stats['server'] + self.stats['both']) / len(jar_files) * 100) if jar_files else 0
        print(f"✅ Success rate: {success_rate:.1f}%")
        
        # Save report
        self.save_report(results)
        
        if self.stats['unknown'] > 0:
            self.logger.warning(f"{self.stats['unknown']} mods could not be identified.")
            self.logger.info("Check the report for manual review.")
        
        self.logger.success("Organization completed!")
        self.logger.info(f"Check organized folders in: {self.mods_folder}")