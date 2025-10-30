#!/usr/bin/env python3
"""
This script generates a 'ground_truth_tags.json' file automatically
by reading subjective tags from final_analysis.csv and matching them
to audio files in the specified folder.
"""

import os
import json
import argparse
import csv
import sys
from pathlib import Path

# Define the output file path. Let's place it in the project root.
PROJECT_ROOT = Path(__file__).parent.parent
OUTPUT_FILE = PROJECT_ROOT / "ground_truth_tags.json"
CSV_FILE = PROJECT_ROOT / "data" / "final_analysis.csv"


def load_csv_data(csv_file_path: Path) -> list:
    """
    Loads the CSV data and creates a list of (new_name, tags) tuples.
    """
    data_list = []

    try:
        with open(csv_file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Column O is 'new_preset_name', columns P-T are attributes 1-5
                new_name = row.get('new_preset_name', '').strip()
                if not new_name:
                    continue

                # Get attributes from columns P-T (attribute_1 to attribute_5)
                tags = []
                for i in range(1, 6):
                    attr = row.get(f'attribute_{i}', '').strip()
                    if attr:
                        tags.append(attr)

                if tags:
                    data_list.append((new_name, tags))

        print(f"Loaded {len(data_list)} preset-tag mappings from {csv_file_path}")
        return data_list

    except FileNotFoundError:
        print(f"Error: CSV file not found at {csv_file_path}")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading CSV file: {e}")
        sys.exit(1)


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
    Main function to generate ground truth tags from CSV data.
    """
    # Load CSV data
    data_list = load_csv_data(CSV_FILE)

    # Load existing data
    all_data, tagged_files = load_existing_data(OUTPUT_FILE)
    print(f"Loaded {len(all_data)} existing tags from {OUTPUT_FILE.name}")

    # Add all data from CSV
    for new_name, tags in data_list:
        if new_name not in tagged_files:
            print(f"Adding: {new_name} -> {tags}")
            all_data.append({
                "filename": new_name,
                "tags": tags
            })

    # Save all data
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
