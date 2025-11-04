#!/usr/bin/env python3
"""
Main script - Only processes newly downloaded files
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from helpers.audio_collection import YouTubeAudioCollector, AudioProcessor, QualityController


def main():
    print("="*60)
    print("BANGLADESH AUDIO DATA COLLECTION")
    print("="*60)
    
    # Step 1: Download from YouTube (with duplicate checking)
    print("\nSTEP 1: Downloading from YouTube...")
    print("="*60)
    collector = YouTubeAudioCollector(base_dir="ml_data")
    collector.download_from_csv("scripts/youtube_urls.csv")
    collector.save_metadata()
    
    # ✅ Get list of NEWLY downloaded files only
    newly_downloaded = collector.get_newly_downloaded_files()
    
    if len(newly_downloaded) == 0:
        print("\n" + "="*60)
        print("ℹ️  NO NEW FILES DOWNLOADED")
        print("="*60)
        print("All URLs were either already downloaded or failed.")
        print("Skipping processing step.")
        print("="*60)
        return
    
    print(f"\n{'='*60}")
    print(f"📋 NEW FILES TO PROCESS: {len(newly_downloaded)}")
    print(f"{'='*60}")
    for f in newly_downloaded:
        print(f"  • {f['category']}: {f['filename']}")
    
    # Step 2: Process ONLY newly downloaded files
    print("\n" + "="*60)
    print("STEP 2: Processing ONLY newly downloaded files...")
    print("="*60)
    
    processor = AudioProcessor(
        base_dir="ml_data",
        segment_duration=10000,
        silence_threshold_db=-45,
        min_speech_percentage=30
    )
    
    # ✅ Process only new files (not all raw data)
    total_segments = processor.process_specific_files(newly_downloaded)
    processor.save_metadata()
    
    # Step 3: Quality control on new segments only
    if total_segments > 0:
        print("\n" + "="*60)
        print("STEP 3: Quality control...")
        qc = QualityController(base_dir="ml_data")
        qc.verify_all()
    
    print("\n" + "="*60)
    print("✓ COLLECTION COMPLETE!")
    print(f"{'='*60}")
    print(f"New files downloaded: {len(newly_downloaded)}")
    print(f"New segments created: {total_segments}")
    print("="*60)


if __name__ == "__main__":
    main()
