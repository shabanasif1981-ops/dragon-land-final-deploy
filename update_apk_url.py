#!/usr/bin/env python3
"""
GitHub Codespaces APK URL Updater
Automatically updates APK with the actual GitHub Codespaces URL
"""

import os
import re
import sys
import zipfile
import tempfile
import shutil
from pathlib import Path

class APKURLUpdater:
    def __init__(self, apk_path):
        self.apk_path = Path(apk_path)
        self.temp_dir = None
        
    def extract_apk(self):
        """Extract APK for URL replacement"""
        self.temp_dir = tempfile.mkdtemp(prefix="apk_update_")
        
        with zipfile.ZipFile(self.apk_path, 'r') as zip_ref:
            zip_ref.extractall(self.temp_dir)
        
        return self.temp_dir
    
    def update_url_in_files(self, new_url):
        """Replace placeholder URL with actual GitHub Codespaces URL"""
        
        # Find and replace placeholder URL
        placeholder_patterns = [
            r'https://your-github-codespaces-url\.github\.dev',
            r'http://your-github-codespaces-url\.github\.dev',
            r'your-github-codespaces-url\.github\.dev'
        ]
        
        updated_files = 0
        
        for root, dirs, files in os.walk(self.temp_dir):
            for file in files:
                if file.endswith(('.xml', '.txt', '.json', '.config', '.ini', '.properties')):
                    file_path = os.path.join(root, file)
                    
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                        
                        original_content = content
                        
                        for pattern in placeholder_patterns:
                            content = re.sub(pattern, new_url, content, flags=re.IGNORECASE)
                        
                        if content != original_content:
                            with open(file_path, 'w', encoding='utf-8') as f:
                                f.write(content)
                            updated_files += 1
                    
                    except Exception as e:
                        print(f"Warning: Could not update {file}: {e}")
        
        return updated_files
    
    def rebuild_apk(self):
        """Rebuild APK with updated URLs"""
        output_path = self.apk_path.parent / f"{self.apk_path.stem}_final.apk"
        
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zip_ref:
            for root, dirs, files in os.walk(self.temp_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arc_name = os.path.relpath(file_path, self.temp_dir)
                    zip_ref.write(file_path, arc_name)
        
        return output_path
    
    def cleanup(self):
        """Clean up temporary directory"""
        if self.temp_dir and os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def update_apk_url(self, new_url):
        """Update APK with new GitHub Codespaces URL"""
        
        try:
            print(f"\n🔄 Updating APK with GitHub Codespaces URL: {new_url}")
            
            # Extract APK
            self.extract_apk()
            
            # Update URLs in files
            updated_files = self.update_url_in_files(new_url)
            print(f"✓ Updated {updated_files} files with new URL")
            
            # Rebuild APK
            updated_apk = self.rebuild_apk()
            
            print(f"✅ APK updated successfully: {updated_apk}")
            
            # Clean up
            self.cleanup()
            
            return updated_apk
            
        except Exception as e:
            print(f"❌ Error updating APK: {e}")
            self.cleanup()
            return None

# Auto-update script that can be run in GitHub Codespaces
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python update_apk_url.py <github-codespaces-url> [apk-path]")
        print("\nExample:")
        print("python update_apk_url.py https://ayan9252-dragon-land-clean-vpqjrv6jp4g-8080.github.dev/")
        sys.exit(1)
    
    new_url = sys.argv[1]
    
    # Find the GitHub Codespaces APK
    apk_dir = Path("/workspace/full thang")
    github_apks = list(apk_dir.glob("*_github_codespaces.apk"))
    
    if github_apks:
        apk_path = github_apks[-1]
        print(f"Using GitHub Codespaces APK: {apk_path}")
    else:
        print("❌ No GitHub Codespaces APK found")
        sys.exit(1)
    
    # Update the APK
    updater = APKURLUpdater(str(apk_path))
    result = updater.update_apk_url(new_url)
    
    if result:
        print(f"\n🎯 FINAL APK READY: {result}")
        print(f"🌐 Server URL: {new_url}")
        print(f"📱 Upload to Appetize.io for testing")
    else:
        print("❌ Failed to update APK")
