# Telegram Bot File Manager

A powerful desktop application with an intuitive GUI for browsing, searching, and downloading files from Telegram bots. Perfect for managing large collections of media files, TV series, movies, and documents shared through Telegram bots.

![Python Version](https://img.shields.io/badge/python-3.7+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)

## 🌟 Features

- **Easy Bot Integration** - Connect to any Telegram bot with a simple username
- **Advanced Search & Scanning** - Search for files across bot messages and all your dialogs
- **Intelligent File Detection** - Automatically finds files sent by or via specific bots
- **Intuitive GUI** - User-friendly interface built with Tkinter featuring sidebar navigation
- **Real-time Progress Tracking** - Embedded progress bars for scanning and downloading
- **Cancelable Operations** - Stop scans mid-process without losing results
- **Recent History** - Quick access to recently used bots, searches, and downloads
- **Bulk Operations** - Handle multiple files and large result sets efficiently
- **Direct Downloads** - Download selected files directly to your computer with progress tracking
- **Export Lists** - Export file listings to text files for reference
- **Session Management** - Saves your login session for quick reconnection
- **Auto-connect Option** - Optional automatic connection on startup
- **Multi-format Support** - Handles videos, documents, audio, photos, and more
- **Configuration Persistence** - All settings and history saved automatically
- **Real-time Logging** - Track all operations with detailed activity logs

## 📸 Screenshots

![Main Interface](screenshots/main-interface.png)
*Main application interface with connection panel and search controls and search results*

> **Note:** Screenshots are located in the `screenshots/` folder. If you haven't added them yet, please create this folder and add your screenshots.

## 🚀 Getting Started

### Option 1: Download Standalone Executable (Recommended)

The easiest way to use Telegram Bot File Manager is to download the pre-built executable from the [Releases](https://github.com/GihanIT/Telegram-Bot-File-Manager/releases) page.

**Windows Users:**
1. Go to [Releases](https://github.com/GihanIT/Telegram-Bot-File-Manager/releases)
2. Download the latest `TG-Bot-Scraper.exe`
3. Run the executable (no installation required)
4. Follow the first-time setup instructions below

### Option 2: Run from Source

#### Prerequisites

- Python 3.7 or higher
- Telegram account
- Telegram API credentials (API ID and API Hash)

#### Installation

1. **Clone the repository**
```bash
git clone https://github.com/GihanIT/Telegram-Bot-File-Manager.git
cd Telegram-Bot-File-Manager
```

2. **Install required packages**
```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install telethon
```

3. **Get Telegram API Credentials**
   - Visit [https://my.telegram.org](https://my.telegram.org)
   - Log in with your phone number
   - Go to "API Development Tools"
   - Create a new application:
     - **App title**: `Telegram Bot File Manager` (or any name)
     - **Short name**: `tgfilemanager` (5-32 alphanumeric characters)
     - **Platform**: Select `Desktop`
     - **Description**: Brief description of your use case
   - Copy your **API ID** (number) and **API Hash** (long string)

#### Running the Application

```bash
python telegram_scraper.py
```

## 📖 Usage Guide

### First Time Setup

1. **Launch the application**
2. **Enter your credentials:**
   - API ID (from Telegram)
   - API Hash (from Telegram)
   - Phone number (with country code, e.g., `+94771234567`)
3. **Optional:** Check "Auto connect on startup" for automatic connection
4. **Click "Connect"**
5. **Enter verification code** when prompted (check your Telegram app)
6. **If you have 2FA enabled**, enter your password when asked

Your credentials and session are saved automatically for future use.

### Searching for Files

1. **Enter Bot Username** (e.g., `@YourBotName` or `YourBotName`)
   - Click on recently used bots in the sidebar for quick access
2. **Enter Search Query** (e.g., `Breaking Bad Season 1`)
   - Or select from recent searches in the sidebar
3. **Set Max Messages per Chat** (default: 200)
4. **Enable/Disable "Scan all chats"**:
   - **Enabled**: Scans all your dialogs for files from the bot (comprehensive but slower)
   - **Disabled**: Only searches the bot's private messages (faster)
5. **Click "Search Files"**
6. **Monitor progress** in the embedded progress bar
7. **Stop scanning** anytime by clicking "Stop Scan"
8. Results populate in the table as they're found

### Understanding Search Results

The results table displays:
- **Idx**: Result index number
- **Chat**: Where the file was found (bot PM or other chat)
- **MsgID**: Telegram message ID
- **FileName**: Name of the file
- **Size**: File size in human-readable format
- **Type**: File type (video, document, audio, photo, etc.)
- **Date**: When the file was posted

### Downloading Files

1. **Select a file** from the results table
2. **Double-click** to view details OR
3. **Click "Download Selected"** to start download
4. **Monitor download progress** in the embedded progress bar
5. Files are saved to the folder specified in "Save folder" (default: `downloads/`)
6. Recent downloads appear in the sidebar for quick reference

### Additional Features

- **Clear Results**: Remove all search results from the table
- **Export List**: Save current results to `file_list.txt` with detailed information
- **Recent Sidebar**: Quick access to:
  - Recently used bots (click to autofill)
  - Recent searches (click to autofill)
  - Recent downloads (double-click to view path)
- **Activity Log**: Monitor all operations in real-time at the bottom of the window
- **Disconnect**: Safely disconnect from Telegram when done

## 🛠️ Configuration

### Configuration File

Settings are automatically saved to `config.json` including:
- API credentials (for convenience)
- Phone number
- Auto-connect preference
- Recently used bots (up to 12)
- Recent searches (up to 12)
- Recent downloads (up to 12)

### Session Files

Session files are automatically created as `session_<phone_number>.session`. These files store your authentication and allow quick reconnection without re-entering codes.

**To reset your session:**
```bash
# Delete session files
rm session_*.session
# Or on Windows
del session_*.session
```

### Download Location

By default, files are downloaded to the `downloads/` folder in the application directory. You can change this in the "Save folder" field before downloading.

The folder is created automatically if it doesn't exist.

## 📋 Requirements

```
telethon>=1.24.0
```

## 🎯 Use Cases

- **Media Management**: Browse and download movies, TV series, and documentaries
- **File Organization**: Search through large bot archives efficiently
- **Batch Downloads**: Queue multiple files for download
- **Content Discovery**: Explore file collections without manual scrolling
- **Archive Creation**: Export file lists for cataloging
- **Cross-Chat Search**: Find files from a specific bot across all your chats

## 🔍 How It Works

### Search Modes

**Bot PM Search:**
- Sends your query to the bot
- Searches the bot's private messages
- Fast and targeted

**All Chats Scan (when enabled):**
- Scans up to 500 of your recent dialogs
- Finds files sent by, via, or forwarded from the specified bot
- Comprehensive but takes longer
- Shows real-time progress with percentage

### File Detection

The application detects files that are:
- Directly from the bot
- Sent via the bot (inline)
- Forwarded from the bot
- Documents, videos, audio, photos
- Text references containing file extensions

## ⚠️ Important Notes

- **Rate Limits**: Telegram has rate limits. The app includes delays to prevent issues
- **Bot Permissions**: Make sure you have access to the bot before searching
- **Legal Use**: Only download content you have rights to access
- **Session Security**: Keep your session files secure and private
- **API Credentials**: Never share your API ID, API Hash, or session files
- **Scan Time**: Full dialog scans can take several minutes depending on your chat count
- **Internet Connection**: Stable connection required for best performance

## 🐛 Troubleshooting

### "Failed to connect" Error
- Verify your API ID and API Hash are correct
- Check your internet connection
- Delete old session files and try again
- Ensure you're entering the verification code correctly

### "Event loop is closed" Error
- Close the application completely
- Delete session files (`session_*.session`)
- Restart the application

### Bot Not Responding
- Make sure the bot username is correct (with or without @)
- Verify you have started the bot at least once in Telegram
- Check if the bot is currently active
- Try sending a message to the bot manually first

### No Results Found
- Try different search terms
- Increase "Max messages per chat" limit
- Enable "Scan all chats" for comprehensive search
- Wait a few seconds after the search completes
- Some bots may require specific command formats

### Scan is Slow
- Disable "Scan all chats" for faster bot PM-only search
- Reduce "Max messages per chat" value
- Use more specific search queries
- Click "Stop Scan" if you have enough results

### Download Fails
- Check your internet connection
- Ensure you have write permissions to the download folder
- Verify sufficient disk space
- Try downloading again (Telegram may have temporary issues)

## 🔒 Privacy & Security

- Your credentials are stored locally in `config.json`
- Session files are encrypted by Telethon
- No data is sent to third parties
- API credentials are never logged
- All operations are performed directly with Telegram's servers
- You can delete `config.json` and session files anytime to clear stored data

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions are welcome! We'd love your help to make this project even better.

### How to Contribute

1. **Fork the project**
2. **Create your feature branch**
   ```bash
   git checkout -b feature/AmazingFeature
   ```
3. **Commit your changes**
   ```bash
   git commit -m 'Add some AmazingFeature'
   ```
4. **Push to the branch**
   ```bash
   git push origin feature/AmazingFeature
   ```
5. **Open a Pull Request**

### Contribution Ideas

- Add new search filters and sorting options
- Implement batch download functionality
- Add support for more file types
- Improve UI/UX design
- Add multi-language support
- Create better error handling
- Write unit tests
- Improve documentation
- Add new features you think would be useful

### Reporting Issues

Found a bug or have a suggestion? Please open an issue on GitHub with:
- Clear description of the problem or suggestion
- Steps to reproduce (for bugs)
- Expected vs actual behavior
- Screenshots if applicable
- Your environment (OS, Python version, etc.)

## 👏 Acknowledgments

- Built with [Telethon](https://github.com/LonamiWebs/Telethon) - Powerful Telegram client library
- GUI powered by Tkinter - Python's standard GUI framework
- Inspired by the need for better Telegram bot file management
- Thanks to all contributors who help improve this project

## 📧 Contact

**Project Link**: [https://github.com/GihanIT/Telegram-Bot-File-Manager](https://github.com/GihanIT/Telegram-Bot-File-Manager)

**Issues & Support**: [GitHub Issues](https://github.com/GihanIT/Telegram-Bot-File-Manager/issues)

## ⭐ Show Your Support

Give a ⭐️ if this project helped you! Your support motivates continued development.

## 📊 Project Stats

- **Language**: Python
- **GUI Framework**: Tkinter
- **Telegram Library**: Telethon
- **License**: MIT
- **Status**: Active Development

---

**Disclaimer**: This tool is for personal use only. Respect copyright laws and Telegram's Terms of Service. The developers are not responsible for misuse of this software. Use responsibly and only access content you have permission to download.