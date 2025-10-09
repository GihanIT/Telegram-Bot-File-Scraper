# Telegram Bot File Scraper

A powerful desktop application with GUI for browsing, searching, and downloading files from Telegram bots. Perfect for managing large collections of media files, TV series, movies, and documents shared through Telegram bots.

![Python Version](https://img.shields.io/badge/python-3.7+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)

## 🌟 Features

- **Easy Bot Integration** - Connect to any Telegram bot with a simple username
- **Advanced Search** - Search for files across bot messages with keyword queries
- **Intuitive GUI** - User-friendly interface built with Tkinter
- **File Management** - Browse, filter, and organize search results
- **Bulk Operations** - Handle multiple files and large result sets efficiently
- **Direct Downloads** - Download selected files directly to your computer
- **Export Lists** - Export file listings to text files for reference
- **Session Management** - Saves your login session for quick reconnection
- **Multi-format Support** - Handles videos, documents, audio, and more
- **Real-time Logging** - Track all operations with detailed activity logs

## 📸 Screenshots

*Coming soon*

## 🚀 Getting Started

### Prerequisites

- Python 3.7 or higher
- Telegram account
- Telegram API credentials (API ID and API Hash)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/telegram-bot-file-scraper.git
cd telegram-bot-file-scraper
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
     - **App title**: `Telegram File Scraper` (or any name)
     - **Short name**: `tgfilescraper` (5-32 alphanumeric characters)
     - **Platform**: Select `Desktop`
     - **Description**: Brief description of your use case
   - Copy your **API ID** (number) and **API Hash** (long string)

### Running the Application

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
3. **Click "Connect"**
4. **Enter verification code** when prompted (check your Telegram app)
5. **If you have 2FA enabled**, enter your password when asked

### Searching for Files

1. **Enter Bot Username** (e.g., `@YourBotName`)
2. **Enter Search Query** (e.g., `Breaking Bad Season 1`)
3. **Set Max Messages** (default: 100, increase for more results)
4. **Click "Search Files"**
5. Wait for results to populate in the table

### Downloading Files

1. **Select a file** from the results table
2. **Double-click** to view details OR
3. **Click "Download Selected"** to download
4. Files are saved to the `downloads/` folder

### Additional Features

- **Clear Results**: Remove all search results from the table
- **Export List**: Save current results to `file_list.txt`
- **Activity Log**: Monitor all operations in real-time

## 🛠️ Configuration

### Session Files

Session files are automatically created as `session_<phone_number>.session`. These files store your authentication and allow quick reconnection without re-entering codes.

To reset your session:
```bash
# Delete session files
rm session_*.session
```

### Download Location

By default, files are downloaded to the `downloads/` folder in the application directory. This folder is created automatically on first run.

## 📋 Requirements

```
telethon>=1.24.0
```

Create a `requirements.txt` file with the above content.

## 🤝 Use Cases

- **Media Management**: Browse and download movies, TV series, and documentaries
- **File Organization**: Search through large bot archives efficiently
- **Batch Downloads**: Queue multiple files for download
- **Content Discovery**: Explore file collections without manual scrolling
- **Archive Creation**: Export file lists for cataloging

## ⚠️ Important Notes

- **Rate Limits**: Telegram has rate limits. Don't spam requests too quickly
- **Bot Permissions**: Make sure you have access to the bot before searching
- **Legal Use**: Only download content you have rights to access
- **Session Security**: Keep your session files secure and private
- **API Credentials**: Never share your API ID, API Hash, or session files

## 🐛 Troubleshooting

### "Failed to connect" Error
- Verify your API ID and API Hash are correct
- Check your internet connection
- Delete old session files and try again

### "Event loop is closed" Error
- Close the application completely
- Delete session files
- Restart the application

### Bot Not Responding
- Make sure the bot username is correct (include @)
- Verify you have started the bot at least once
- Check if the bot is currently active

### No Results Found
- Try different search terms
- Increase "Max Messages" limit
- Wait a few seconds after sending the query

## 🔒 Privacy & Security

- Your credentials are stored locally only
- Session files are encrypted by Telegram
- No data is sent to third parties
- API credentials are never logged

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👏 Acknowledgments

- Built with [Telethon](https://github.com/LonamiWebs/Telethon) - Telegram client library
- GUI powered by Tkinter
- Inspired by the need for better Telegram bot file management

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📧 Contact

Project Link: [https://github.com/GihanIT/Telegram-Bot-File-Manager](https://github.com/GihanIT/Telegram-Bot-File-Manager)

## ⭐ Show Your Support

Give a ⭐️ if this project helped you!

---

**Disclaimer**: This tool is for personal use only. Respect copyright laws and Telegram's Terms of Service. The developers are not responsible for misuse of this software.