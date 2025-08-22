"""Entry point for the Minecraft Mod Organizer."""

import asyncio
import argparse
import sys
from pathlib import Path

from organizer import ModOrganizer


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Minecraft Mod Organizer - Automatically organize mods by client/server compatibility",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py /path/to/mods/folder
  python main.py /path/to/mods/folder --debug
  python main.py --help
        """
    )
    
    parser.add_argument(
        'mods_folder',
        nargs='?',
        help='Path to the folder containing mod JAR files'
    )
    
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug output for detailed logging'
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version='Minecraft Mod Organizer v3.0'
    )
    
    return parser.parse_args()


async def main():
    """Main entry point."""
    args = parse_arguments()
    
    # Get mods folder path
    if args.mods_folder:
        mods_path = args.mods_folder
    else:
        print("🤖 Minecraft Mod Organizer v3.0")
        print("=" * 40)
        mods_path = input("📁 Enter the path to your mods folder: ").strip()
        
        if not mods_path:
            print("❌ No path provided!")
            sys.exit(1)
        
        if not args.debug:
            debug_input = input("🐛 Enable debug mode? (y/N): ").lower()
            args.debug = debug_input.startswith('y')
    
    # Validate path
    mods_folder = Path(mods_path)
    if not mods_folder.exists():
        print(f"❌ Folder not found: {mods_path}")
        sys.exit(1)
    
    if not mods_folder.is_dir():
        print(f"❌ Path is not a directory: {mods_path}")
        sys.exit(1)
    
    # Create organizer and run
    try:
        organizer = ModOrganizer(str(mods_folder), debug=args.debug)
        await organizer.organize_mods()
    except KeyboardInterrupt:
        print("\n⚠️  Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        if args.debug:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    # Handle Windows event loop policy
    if sys.platform.startswith('win'):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    asyncio.run(main())