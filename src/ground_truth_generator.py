#!/usr/bin/env python3
"""
This script interactively generates a 'ground_truth_tags.json' file
by playing audio files from a specified folder and prompting the user
for subjective, human-perceived tags.
"""

import os
import json
import argparse
import subprocess
import sys
from pathlib import Path

# Define the output file path. Let's place it in the project root.
PROJECT_ROOT = Path(__file__).parent.parent
OUTPUT_FILE = PROJECT_ROOT / "ground_truth_tags.json"


def play_sound(file_path: Path):
    """
    Tries to play a sound file using OS-specific commands.
    """
    platform = sys.platform
    command = []

    try:
        if platform == "darwin":  # macOS
            command = ["afplay", str(file_path)]
        elif platform == "win32":  # Windows
            # 'start' is a shell command, so shell=True is needed
            # This will open the default media player
            os.startfile(str(file_path))
            return  # os.startfile doesn't wait
        elif platform.startswith("linux"):  # Linux
            # Try a few common players
            if shutil.which("aplay"):
                command = ["aplay", str(file_path)]
            elif shutil.which("paplay"):
                command = ["paplay", str(file_path)]
            elif shutil.which("xdg-open"):
                command = ["xdg-open", str(file_path)]
            else:
                print("  (Could not find 'aplay', 'paplay', or 'xdg-open' to play audio.)")
                return
        else:
            print(f"  (Auto-play not supported on this platform: {platform})")
            return

        if command:
            # Run the command
            subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    except Exception as e:
        print(f"  (Could not auto-play audio: {e})")
        print("  Please play the file manually.")


def load_existing_data(file_path: Path) -> (list, set):
    """
    Loads existing ground truth data if the file exists.
    Returns the full data list and a set of already-tagged filenames.
    """
    if not file_path.exists():
        return [], set()

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Get a set of filenames that are already in the JSON
        tagged_files = {item.get("filename") for item in data}
        return data, tagged_files
    except json.JSONDecodeError:
        print(f"Warning: {file_path} is corrupted. Starting fresh.")
        return [], set()


def save_data(file_path: Path, data: list):
    """
    Saves the data list to the JSON file with nice formatting.
    """
    try:
        # Sort data by filename for consistency
        data.sort(key=lambda x: x.get("filename", ""))
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        print(f"\nSuccessfully saved {len(data)} entries to {file_path}")
    except IOError as e:
        print(f"\nError: Could not save data to {file_path}: {e}")


def main():
    """
    Main function to run the interactive tagging script.
    """
    parser = argparse.ArgumentParser(
        description="Interactively create ground truth tags for audio files."
    )
    parser.add_argument(
        "audio_folder",
        type=str,
        help="Path to the folder containing .wav files to tag (e.g., 'output/previews')."
    )
    args = parser.parse_args()

    audio_folder = Path(args.audio_folder)
    if not audio_folder.is_dir():
        print(f"Error: Folder not found at {audio_folder}")
        sys.exit(1)

    # Load existing data
    all_data, tagged_files = load_existing_data(OUTPUT_FILE)
    print(f"Loaded {len(all_data)} existing tags from {OUTPUT_FILE.name}")

    # Find audio files to tag
    all_audio_files = list(audio_folder.glob("*.wav"))
    new_files_to_tag = [
        f for f in all_audio_files if f.name not in tagged_files
    ]

    if not new_files_to_tag:
        print("No new audio files to tag. All files in folder are already in the JSON.")
        sys.exit(0)

    print(f"Found {len(new_files_to_tag)} new files to tag...")

    try:
        for i, file_path in enumerate(new_files_to_tag):
            print("-" * 30)
            print(f"Tagging file {i + 1} / {len(new_files_to_tag)}")
            print(f"File: {file_path.name}\n")

            # Play the sound
            play_sound(file_path)

            # Prompt user for tags
            prompt = "Enter tags (comma-separated), 's' to skip, 'q' to quit: "
            user_input = input(prompt).strip().lower()

            if user_input == 'q':
                print("Quit command received. Saving progress...")
                break  # Exit the loop
            
            if user_input == 's' or not user_input:
                print("Skipping file.")
                continue  # Go to the next file
            
            # Process tags
            tags = [tag.strip().capitalize() for tag in user_input.split(',') if tag.strip()]
            
            if tags:
                print(f"  -> Tags: {tags}")
                all_data.append({
                    "filename": file_path.name,
                    "tags": tags
                })
            else:
                print("No valid tags entered. Skipping file.")

    except KeyboardInterrupt:
        print("\nInterrupted by user. Saving progress...")
    
    finally:
        # Save all data (old + new)
        if all_data:
            save_data(OUTPUT_FILE, all_data)
        else:
            print("No data to save.")

if __name__ == "__main__":
    # Add project root to path to find 'src'
    sys.path.insert(0, str(PROJECT_ROOT))
    
    # We don't need to import from src for this script,
    # but it's good practice if we were.
    
    main()
