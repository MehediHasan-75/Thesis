import os
import re
import sys

def renumber_audio_files(directory_path):
    """
    Renumbers audio files with pattern name_####.wav to be sequential in the 'train' folder,
    renumbering only the part after the underscore.
    
    Args:
        directory_path: Path to directory containing audio files
    """
    # Define the path to the 'train' folder
    train_directory = os.path.join(directory_path, 'train')
    
    # Check if 'train' directory exists
    if not os.path.exists(train_directory):
        print(f"Error: 'train' directory not found: {train_directory}")
        return
    
    # Get all wav files in the 'train' directory
    wav_files = [f for f in os.listdir(train_directory) if f.endswith('.wav')]
    
    if not wav_files:
        print(f"No .wav files found in {train_directory}")
        return
    
    # Group files by their prefix (name before the number)
    file_groups = {}
    pattern = r'^(.+?)_(\d+)\.wav$'
    
    for filename in wav_files:
        match = re.match(pattern, filename)
        if match:
            prefix = match.group(1)
            number = int(match.group(2))
            if prefix not in file_groups:
                file_groups[prefix] = []
            file_groups[prefix].append((filename, number))
        else:
            print(f"Warning: Skipping file with unexpected format: {filename}")
    
    # Sort each group by number and prepare rename operations
    rename_operations = []
    
    for prefix, files in file_groups.items():
        # Sort by the original number
        files.sort(key=lambda x: x[1])
        
        # Create sequential renaming starting from 0000
        for new_index, (old_filename, old_number) in enumerate(files):
            new_filename = f"{prefix}_{new_index:04d}.wav"
            if old_filename != new_filename:
                rename_operations.append({
                    'prefix': prefix,
                    'old': old_filename,
                    'new': new_filename,
                    'old_num': old_number,
                    'new_num': new_index
                })
    
    # Display summary
    print(f"Directory: {train_directory}\n")
    print("=" * 60)
    
    for prefix, files in sorted(file_groups.items()):
        print(f"\n{prefix}:")
        print(f"  Total files: {len(files)}")
        numbers = sorted([num for _, num in files])
        print(f"  Current numbering: {min(numbers)} to {max(numbers)}")
        
        # Check for gaps
        gaps = []
        for i in range(len(numbers) - 1):
            if numbers[i+1] - numbers[i] > 1:
                gaps.append(f"{numbers[i]} → {numbers[i+1]}")
        
        if gaps:
            print(f"  ⚠️  Gaps found: {', '.join(gaps[:3])}{'...' if len(gaps) > 3 else ''}")
            print(f"  Will renumber to: 0 to {len(files)-1}")
        else:
            if numbers[0] != 0:
                print(f"  ⚠️  Starts at {numbers[0]} instead of 0")
                print(f"  Will renumber to: 0 to {len(files)-1}")
            else:
                print(f"  ✓ Already sequential from 0 to {len(files)-1}")
    
    print("\n" + "=" * 60)
    
    # Show rename operations
    if rename_operations:
        print(f"\nFiles to rename: {len(rename_operations)}")
        
        print("\nRename operations:")
        for op in rename_operations[:20]:  # Show first 20
            print(f"  {op['old']} → {op['new']}")
        
        if len(rename_operations) > 20:
            print(f"  ... and {len(rename_operations) - 20} more")
        
        # Perform actual renaming
        print("\nRenaming files...")
        success_count = 0
        last_renamed_file = None  # Variable to track the last renamed file
        for op in rename_operations:
            old_path = os.path.join(train_directory, op['old'])
            new_path = os.path.join(train_directory, op['new'])
            
            try:
                os.rename(old_path, new_path)
                success_count += 1
                last_renamed_file = op['new']  # Update last renamed file
            except Exception as e:
                print(f"  Error renaming {op['old']}: {e}")
        
        print(f"\n✓ Successfully renamed {success_count} files!")
        
        # Display the last renamed file
        if last_renamed_file:
            print(f"Last renamed file: {last_renamed_file}")
    else:
        print("\n✓ All files are already numbered sequentially!")


if __name__ == "__main__":
    # Usage instructions
    print("Audio File Renumbering Script")
    print("=" * 60)
    
    if len(sys.argv) < 2:
        print("\nUsage:")
        print("  python make_sequence.py <directory_path>")
        print("\nExamples:")
        print("  python make_sequence.py /Users/mehedihasan/Projects/Thesis/test/processed")
        sys.exit(1)
    
    directory = sys.argv[1]
    
    renumber_audio_files(directory)
