# SRT to Voice Converter

Convert SRT subtitle files to synchronized audio files using AI text-to-speech.

## Features

- 📝 **Parse SRT files** - Read standard subtitle files with timing information
- 🌍 **Auto language detection** - Automatically detect the language or manually specify
- 🎙️ **High-quality AI voices** - Uses Microsoft Edge TTS (free, 100+ voices)
- ⏱️ **Perfect synchronization** - Audio matches subtitle timing precisely
- 🎵 **Multiple formats** - Output as MP3, WAV, or other audio formats

## Installation

### Prerequisites

- Python 3.7 or higher
- ffmpeg (required by pydub)

#### Install ffmpeg:

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt-get install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html) or use `choco install ffmpeg`

### Setup

1. Clone or download this repository

2. Create a virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Convert an SRT file (language auto-detected):
```bash
python srt_to_voice.py example.srt
```

This will create `example.mp3` in the same directory.

### Specify Output File

```bash
python srt_to_voice.py input.srt -o my_audio.mp3
```

### Specify Language

```bash
python srt_to_voice.py input.srt -l es  # Spanish
python srt_to_voice.py input.srt -l fr  # French
python srt_to_voice.py input.srt -l ja  # Japanese
```

### Use Specific Voice

```bash
python srt_to_voice.py input.srt -v en-GB-SoniaNeural
python srt_to_voice.py input.srt -v es-MX-DaliaNeural
```

### List Available Voices

To see all available voices:
```bash
edge-tts --list-voices
```

Filter by language:
```bash
edge-tts --list-voices | grep "en-"
```

## Supported Languages

The converter supports 100+ languages including:

- English (en) - Multiple accents: US, UK, AU, IN, etc.
- Spanish (es) - Spain, Mexico, Argentina, etc.
- French (fr)
- German (de)
- Italian (it)
- Portuguese (pt)
- Russian (ru)
- Japanese (ja)
- Korean (ko)
- Chinese (zh-cn, zh-tw)
- Arabic (ar)
- Hindi (hi)
- Vietnamese (vi)
- Thai (th)
- And many more...

## How It Works

1. **Parse SRT** - Reads the subtitle file and extracts text + timestamps
2. **Detect Language** - Automatically detects the language (or uses your input)
3. **Generate Speech** - Uses Microsoft Edge TTS to create audio for each subtitle
4. **Synchronize** - Adjusts audio speed and adds silence to match timing
5. **Export** - Combines all segments into a single audio file

## Example SRT File

See `example.srt` for a sample subtitle file format:

```srt
1
00:00:00,000 --> 00:00:03,000
Hello! Welcome to this example.

2
00:00:03,500 --> 00:00:07,000
This is a sample subtitle file.
```

## Advanced Options

### Command-line Help

```bash
python srt_to_voice.py --help
```

### Programmatic Usage

```python
from srt_to_voice import SRTToVoiceConverter
import asyncio

async def convert():
    converter = SRTToVoiceConverter(
        srt_file="input.srt",
        output_file="output.mp3",
        language="en",
        voice="en-US-AriaNeural"
    )
    await converter.convert()

asyncio.run(convert())
```

## Troubleshooting

### "ffmpeg not found"
Install ffmpeg (see Prerequisites above)

### "Import could not be resolved"
Make sure you've installed dependencies: `pip install -r requirements.txt`

### Audio quality issues
Try different voices using the `-v` flag. Neural voices provide the best quality.

### Wrong language detected
Manually specify the language with `-l` flag: `python srt_to_voice.py input.srt -l en`

## Technologies Used

- **pysrt** - SRT file parsing
- **edge-tts** - Microsoft Edge Text-to-Speech (free, high-quality)
- **pydub** - Audio manipulation and export
- **langdetect** - Automatic language detection

## Future Enhancements

Potential improvements:
- GUI interface
- Batch processing multiple files
- Voice customization (speed, pitch)
- Background music mixing
- Export to video with subtitles burned in
- Support for other subtitle formats (VTT, ASS)
- Cloud TTS providers (Google, Azure, AWS)

## License

MIT License - Feel free to use and modify!

## Contributing

Contributions welcome! Feel free to open issues or submit pull requests.
