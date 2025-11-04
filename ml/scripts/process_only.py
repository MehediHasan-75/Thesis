#!/usr/bin/env python3
"""Process existing raw audio files"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from helpers.audio_collection import AudioProcessor, QualityController

def main():
    print("="*60)
    print("PROCESSING RAW AUDIO FILES")
    print("="*60)
    
    # Show summary
    raw_dir = Path("ml_data/raw")
    total = 0
    for cat in sorted(raw_dir.iterdir()):
        if cat.is_dir():
            files = list(cat.glob("*.wav"))
            if files:
                total += len(files)
                print(f"  {cat.name:20s}: {len(files):3d} files")
    print(f"\n  {'Total':20s}: {total:3d} files")
    print("="*60)
    
    # Process
    processor = AudioProcessor(
        base_dir="ml_data",
        segment_duration=10000,
        silence_threshold_db=-45,
        min_speech_percentage=30
    )
    
    segments = processor.process_all_raw_files()
    processor.save_metadata()
    
    if segments > 0:
        print("\n" + "="*60)
        print("QUALITY CONTROL")
        qc = QualityController(base_dir="ml_data")
        qc.verify_all()
    
    print("\n" + "="*60)
    print(f"✓ COMPLETE! Created {segments} segments")
    print("="*60)

if __name__ == "__main__":
    main()
