"""
YouTube Audio Collector
- Checks for existing raw files before download
- Tracks newly downloaded files for processing
"""

import yt_dlp
from pathlib import Path
import pandas as pd
import time
import hashlib


class YouTubeAudioCollector:
    """Download audio from YouTube with duplicate detection"""
    
    def __init__(self, base_dir="ml_data", use_cookies=True, browser='chrome'):
        self.base_dir = Path(base_dir)
        self.raw_dir = self.base_dir / "raw"
        self.processed_dir = self.base_dir / "processed"
        self.use_cookies = use_cookies
        self.browser = browser
        
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        
        self.categories = [
            'azan', 'bus', 'traffic_jam', 'motorcycle', 'protest','train','construction_noise', 'truck', 'bike', 'siren','cng_auto', 'car' 
        ]
        
        for category in self.categories:
            (self.raw_dir / category).mkdir(exist_ok=True)
            (self.processed_dir / category).mkdir(exist_ok=True)
        
        self.metadata = []
        self.downloaded_urls = self._load_downloaded_urls()
        
        # ✅ NEW: Track files downloaded in THIS session
        self.newly_downloaded_files = []
    
    def _load_downloaded_urls(self):
        """Load previously downloaded URLs"""
        downloaded = set()
        metadata_file = self.base_dir / "download_metadata.csv"
        
        if metadata_file.exists():
            try:
                df = pd.read_csv(metadata_file)
                if 'url' in df.columns:
                    downloaded = set(df['url'].dropna())
                    print(f"ℹ️  Loaded {len(downloaded)} previously downloaded URLs")
            except Exception as e:
                print(f"⚠️  Could not load download history: {e}")
        
        return downloaded
    
    def _check_existing_raw_files(self, category):
        """Get list of existing raw files in category"""
        category_dir = self.raw_dir / category
        existing_files = list(category_dir.glob("*.wav"))
        return existing_files
    
    def download_audio(self, url, category, description=""):
        """
        Download audio with comprehensive duplicate checking
        Returns: (success: bool, filepath: str or None)
        """
        if category not in self.categories:
            print(f"Warning: {category} not in predefined categories")
            return False, None
        
        # ✅ CHECK 1: URL already downloaded?
        if url in self.downloaded_urls:
            print(f"⏭️  SKIPPED: Already downloaded this URL")
            return False, None
        
        category_dir = self.raw_dir / category
        
        # ✅ CHECK 2: Count files BEFORE download
        files_before = set(self._check_existing_raw_files(category))
        
        # Configure download options
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': str(category_dir / '%(title)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'wav',
                'preferredquality': '192',
            }],
            'postprocessor_args': [
                '-ar', '48000',
                '-ac', '1',
            ],
            'quiet': False,
            'no_warnings': False,
            'extractor_retries': 5,
            'fragment_retries': 5,
            'skip_unavailable_fragments': True,
            'http_chunk_size': 10485760,
            'nooverwrites': True,  # Don't overwrite existing files
            'socket_timeout': 30,           # 30 second timeout
            'retries': 10,                  # Try 10 times
            'file_access_retries': 10,      # File access retries
            'fragment_retries': 10,         # Fragment retries (increased from 5)
            'extractor_retries': 10,        # Extractor retries (increased from 5)
            'http_chunk_size': 5242880,     # 5MB chunks (smaller = more stable)
        }
        
        # Add cookies
        if self.use_cookies:
            cookie_file = Path('youtube_cookies.txt')
            if cookie_file.exists():
                ydl_opts['cookiefile'] = str(cookie_file)
                print(f"  🍪 Using cookie file")
            else:
                try:
                    ydl_opts['cookiesfrombrowser'] = (self.browser,)
                    print(f"  🍪 Using {self.browser} cookies")
                except Exception as e:
                    print(f"  ⚠️  Cookie error: {e}")
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                print(f"📥 Downloading [{category}]: {url}")
                info = ydl.extract_info(url, download=True)
                
                if info is None:
                    print(f"✗ Failed to extract info")
                    return False, None
                
                # ✅ CHECK 3: Compare files AFTER download
                files_after = set(self._check_existing_raw_files(category))
                new_files = files_after - files_before
                
                if len(new_files) == 0:
                    print(f"⏭️  SKIPPED: File already exists (no new file created)")
                    self.downloaded_urls.add(url)
                    return False, None
                
                # Get the newly downloaded file
                new_file = list(new_files)[0]
                print(f"✓ Downloaded: {new_file.name}")
                
                # ✅ TRACK: Add to newly downloaded files list
                self.newly_downloaded_files.append({
                    'filepath': str(new_file),
                    'category': category,
                    'filename': new_file.name
                })
                
                # Record metadata
                self.metadata.append({
                    'url': url,
                    'category': category,
                    'title': info.get('title', 'Unknown'),
                    'duration': info.get('duration', 0),
                    'description': description,
                    'filename': str(new_file),
                    'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
                    'file_size_mb': new_file.stat().st_size / (1024 * 1024),
                })
                
                self.downloaded_urls.add(url)
                
                return True, str(new_file)
                
        except Exception as e:
            print(f"✗ Error: {str(e)}")
            return False, None
    
    def download_from_csv(self, csv_path):
        """Download all URLs from CSV with duplicate checking"""
        try:
            df = pd.read_csv(csv_path)
            print(f"\n{'='*60}")
            print(f"📋 CSV Summary")
            print(f"{'='*60}")
            print(f"Total URLs in CSV: {len(df)}")
            
            # Show existing files per category
            total_existing = 0
            for category in self.categories:
                existing = self._check_existing_raw_files(category)
                if len(existing) > 0:
                    total_existing += len(existing)
                    print(f"  📁 {category}: {len(existing)} existing raw files")
            
            if total_existing > 0:
                print(f"\n⚠️  Total existing raw files: {total_existing}")
                print(f"✅ Will skip duplicates and only download new files")
            
            print(f"\n{'='*60}")
            print(f"🚀 Starting Downloads")
            print(f"{'='*60}")
            
            downloaded_count = 0
            skipped_count = 0
            
            for idx, row in df.iterrows():
                print(f"\n[{idx+1}/{len(df)}] {row['category']}")
                print(f"─" * 60)
                
                success, filepath = self.download_audio(
                    row['url'],
                    row['category'],
                    row.get('description', '')
                )
                
                if success:
                    downloaded_count += 1
                    print("⏳ Waiting 5 seconds...")
                    time.sleep(5)
                else:
                    skipped_count += 1
            
            print(f"\n{'='*60}")
            print(f"📊 DOWNLOAD SUMMARY")
            print(f"{'='*60}")
            print(f"✅ Downloaded: {downloaded_count} NEW files")
            print(f"⏭️  Skipped:    {skipped_count} (duplicates/existing)")
            print(f"📝 Files ready for processing: {len(self.newly_downloaded_files)}")
            print(f"{'='*60}")
            
        except Exception as e:
            print(f"Error reading CSV: {str(e)}")
    
    def get_newly_downloaded_files(self):
        """
        Get list of files downloaded in THIS session
        Returns: List of dicts with filepath, category, filename
        """
        return self.newly_downloaded_files
    
    def save_metadata(self, filename="download_metadata.csv"):
        """Save metadata (append mode)"""
        if self.metadata:
            metadata_path = self.base_dir / filename
            df_new = pd.DataFrame(self.metadata)
            
            if metadata_path.exists():
                try:
                    df_existing = pd.read_csv(metadata_path)
                    df = pd.concat([df_existing, df_new], ignore_index=True)
                except:
                    df = df_new
            else:
                df = df_new
            
            df = df.drop_duplicates(subset=['url'], keep='last')
            df.to_csv(metadata_path, index=False)
            print(f"\n✅ Metadata saved: {metadata_path}")
    
    def get_download_stats(self):
        """Get download statistics"""
        stats = {}
        for category in self.categories:
            category_dir = self.raw_dir / category
            wav_files = list(category_dir.glob("*.wav"))
            stats[category] = len(wav_files)
        return stats
