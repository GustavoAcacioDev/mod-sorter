Automatically organize your Minecraft Fabric mods by client/server compatibility using official APIs from Modrinth and CurseForge.

## ✨ Features

- **🔍 Multi-Strategy Search**: SHA1 hash lookup, fuzzy matching, and keyword extraction
- **🌐 Dual API Support**: Modrinth (primary) + CurseForge (fallback) 
- **⚡ High Accuracy**: 95%+ success rate on popular mods
- **📊 Detailed Reports**: JSON and text reports with full analysis
- **🚀 Fast & Async**: Concurrent API requests with rate limiting
- **🛡️ Error Resilient**: Graceful handling of network issues and API limits

## 🎯 How It Works

The organizer analyzes each mod JAR file and determines its compatibility:

- **🖥️ Client-only**: Mods that only run on the client (UI, visual, audio)
- **🖲️ Server-only**: Mods that only run on the server (performance, management)  
- **🔄 Both sides**: Mods required on both client and server (content, gameplay)
- **❓ Unknown**: Mods not found in any API (for manual review)

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/minecraft-mod-organizer.git
cd minecraft-mod-organizer

# Install dependencies
uv venv
uv pip install -r requirements.txt
```

### Usage

```bash
# Basic usage
python app/main.py /path/to/your/mods/folder

# With debug output
python app/main.py /path/to/your/mods/folder --debug

# Interactive mode
python app/main.py
```

### Example Output

```
🤖 Minecraft Mod Organizer v3.0
📦 Found 150 mods to organize

[1/150] sodium-fabric-0.5.13+mc1.20.1.jar
🔍 Analyzing: sodium-fabric-0.5.13+mc1.20.1.jar
   🖥️ CLIENT
   📦 Sodium
   🌐 modrinth (hash)
   ⬇️ 44,800,000 downloads

[2/150] alexsmobs-1.22.9.jar
🔍 Analyzing: alexsmobs-1.22.9.jar
   🔄 BOTH
   📦 Alex's Mobs
   🌐 modrinth (search)
   ⬇️ 25,734,000 downloads

📊 FINAL SUMMARY:
🖥️ Client: 35 mods
🖲️ Server: 8 mods  
🔄 Both: 102 mods
❓ Unknown: 5 mods
✅ Success rate: 96.7%
```

## 📁 Output Structure

After organization, your mods folder will contain:

```
mods/
├── client/           # Client-only mods
├── server/           # Server-only mods  
├── both/             # Both sides required
├── unknown/          # Unidentified mods
├── organization_report.json
└── organization_report.txt
```

## 🔧 Configuration

The organizer can be configured by modifying `mod_organizer/config.py`:

```python
@dataclass
class OrganizerConfig:
    search_similarity_threshold: float = 0.7    # Fuzzy matching threshold
    relevance_score_threshold: int = 60         # Minimum relevance score
    cache_enabled: bool = True                  # Enable caching
```

## 🎯 Search Strategies

The organizer uses multiple strategies to identify mods:

### 1. 🔍 SHA1 Hash Lookup (Most Accurate)
- Calculates file hash and searches Modrinth database
- 100% accurate for mods available on Modrinth

### 2. 🧠 Intelligent Keyword Extraction
- Removes version numbers, platform tags, build info
- Extracts meaningful words and combinations
- Uses fuzzy string matching for similarity

### 3. 📚 Known Mod Database
- Maintains mappings for popular mods
- Handles special cases and name variations

### 4. 🌐 Multi-API Fallback
- Modrinth API (primary)
- CurseForge API (fallback)
- Scoring system for best matches

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

### Development Setup

```bash
# Clone and setup
git clone https://github.com/yourusername/minecraft-mod-organizer.git
cd minecraft-mod-organizer

# Install development dependencies
pip install -r requirements.txt

# Run with debug
python main.py --debug /path/to/test/mods
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Modrinth](https://modrinth.com/) for their excellent API
- [CurseForge](https://www.curseforge.com/) for mod data
- The Minecraft modding community

## 🔗 Links

- [Issues](https://github.com/yourusername/minecraft-mod-organizer/issues)
- [Modrinth API Docs](https://docs.modrinth.com/)
- [CurseForge API Docs](https://docs.curseforge.com/)

---

# .gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# Virtual environments
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
ehthumbs.db
Thumbs.db

# Project specific
organization_report.json
organization_report.txt
test_mods/
*.jar

# Logs
*.log