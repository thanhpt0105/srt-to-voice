#!/usr/bin/env python3
"""
SRT to Voice Converter
Converts subtitle files (SRT) to synchronized audio files using AI text-to-speech.
"""

import asyncio
import argparse
import os
import sys
from pathlib import Path
from typing import Optional, List, Tuple

import pysrt
import edge_tts
from pydub import AudioSegment
from pydub.generators import Sine
from langdetect import detect, LangDetectException


class SRTToVoiceConverter:
    """Convert SRT subtitle files to synchronized audio."""
    
    # Map language codes to edge-tts voice names
    VOICE_MAP = {
        'en': 'en-US-AriaNeural',
        'es': 'es-ES-ElviraNeural',
        'fr': 'fr-FR-DeniseNeural',
        'de': 'de-DE-KatjaNeural',
        'it': 'it-IT-ElsaNeural',
        'pt': 'pt-BR-FranciscaNeural',
        'ru': 'ru-RU-SvetlanaNeural',
        'ja': 'ja-JP-NanamiNeural',
        'ko': 'ko-KR-SunHiNeural',
        'zh-cn': 'zh-CN-XiaoxiaoNeural',
        'zh-tw': 'zh-TW-HsiaoChenNeural',
        'ar': 'ar-SA-ZariyahNeural',
        'hi': 'hi-IN-SwaraNeural',
        'vi': 'vi-VN-HoaiMyNeural',
        'th': 'th-TH-PremwadeeNeural',
    }
    
    def __init__(self, srt_file: str, output_file: Optional[str] = None, 
                 language: Optional[str] = None, voice: Optional[str] = None):
        """
        Initialize the converter.
        
        Args:
            srt_file: Path to the SRT file
            output_file: Output audio file path (default: same name as SRT with .mp3)
            language: Language code (e.g., 'en', 'es'). Auto-detected if None.
            voice: Specific voice name. Uses default for language if None.
        """
        self.srt_file = Path(srt_file)
        if not self.srt_file.exists():
            raise FileNotFoundError(f"SRT file not found: {srt_file}")
        
        # Set output file
        if output_file:
            self.output_file = Path(output_file)
        else:
            self.output_file = self.srt_file.with_suffix('.mp3')
        
        self.language = language
        self.voice = voice
        self.subtitles = None
        
    def load_subtitles(self) -> None:
        """Load and parse the SRT file."""
        encodings = ['utf-8', 'utf-16', 'utf-16-le', 'utf-16-be', 'iso-8859-1', 'cp1252']
        
        for encoding in encodings:
            try:
                self.subtitles = pysrt.open(self.srt_file, encoding=encoding)
                print(f"✓ Loaded {len(self.subtitles)} subtitles from {self.srt_file.name} (encoding: {encoding})")
                return
            except (UnicodeDecodeError, UnicodeError):
                continue
        
        raise RuntimeError(f"Failed to parse SRT file: Could not decode with any of the supported encodings: {encodings}")
    
    def detect_language(self) -> str:
        """
        Detect the language from subtitle text.
        
        Returns:
            Language code (e.g., 'en', 'es')
        """
        if self.language:
            return self.language
        
        # Combine first few subtitles for better detection
        sample_text = ' '.join([sub.text for sub in self.subtitles[:10]])
        
        try:
            detected = detect(sample_text)
            print(f"✓ Detected language: {detected}")
            return detected
        except LangDetectException:
            print("⚠ Could not detect language, defaulting to English")
            return 'en'
    
    def get_voice_for_language(self, lang: str) -> str:
        """
        Get the appropriate voice for a language.
        
        Args:
            lang: Language code
            
        Returns:
            Voice name for edge-tts
        """
        if self.voice:
            return self.voice
        
        # Try exact match first
        voice = self.VOICE_MAP.get(lang)
        if voice:
            return voice
        
        # Try base language (e.g., 'en' from 'en-us')
        base_lang = lang.split('-')[0]
        voice = self.VOICE_MAP.get(base_lang)
        if voice:
            return voice
        
        # Default to English
        print(f"⚠ No voice found for '{lang}', using English")
        return self.VOICE_MAP['en']
    
    async def generate_speech(self, text: str, output_path: str, voice: str) -> None:
        """
        Generate speech audio for text using edge-tts.
        
        Args:
            text: Text to convert to speech
            output_path: Where to save the audio file
            voice: Voice name to use
        """
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(output_path)
    
    async def generate_all_segments(self, voice: str) -> List[Tuple[AudioSegment, int, int]]:
        """
        Generate audio segments for all subtitles.
        
        Args:
            voice: Voice name to use
            
        Returns:
            List of (audio_segment, start_ms, end_ms) tuples
        """
        segments = []
        temp_dir = Path("temp_audio")
        temp_dir.mkdir(exist_ok=True)
        
        total = len(self.subtitles)
        for idx, sub in enumerate(self.subtitles, 1):
            print(f"  Processing segment {idx}/{total}: {sub.text[:50]}...")
            
            # Generate audio for this subtitle
            temp_file = temp_dir / f"segment_{idx}.mp3"
            await self.generate_speech(sub.text, str(temp_file), voice)
            
            # Load the audio
            audio = AudioSegment.from_mp3(temp_file)
            
            # Convert SRT time to milliseconds
            start_ms = (sub.start.hours * 3600 + sub.start.minutes * 60 + 
                       sub.start.seconds) * 1000 + sub.start.milliseconds
            end_ms = (sub.end.hours * 3600 + sub.end.minutes * 60 + 
                     sub.end.seconds) * 1000 + sub.end.milliseconds
            
            segments.append((audio, start_ms, end_ms))
            
            # Clean up temp file
            temp_file.unlink()
        
        # Clean up temp directory
        temp_dir.rmdir()
        
        return segments
    
    def create_synchronized_audio(self, segments: List[Tuple[AudioSegment, int, int]]) -> AudioSegment:
        """
        Create a single audio file with proper timing from segments.
        
        Args:
            segments: List of (audio_segment, start_ms, end_ms) tuples
            
        Returns:
            Combined audio segment
        """
        if not segments:
            raise ValueError("No audio segments to combine")
        
        # Find the total duration needed
        max_end = max(end_ms for _, _, end_ms in segments)
        
        # Create silence for the full duration
        final_audio = AudioSegment.silent(duration=max_end)
        
        print(f"✓ Creating synchronized audio (duration: {max_end/1000:.1f}s)...")
        
        # Overlay each segment at its correct position
        for audio, start_ms, end_ms in segments:
            duration = end_ms - start_ms
            
            # Speed up or slow down audio to fit the subtitle duration
            if len(audio) > duration:
                # Speed up (audio is too long)
                speedup = len(audio) / duration
                audio = audio.speedup(playback_speed=speedup)
            elif len(audio) < duration:
                # Add silence at the end (audio is too short)
                silence_needed = duration - len(audio)
                audio = audio + AudioSegment.silent(duration=silence_needed)
            
            # Overlay at the correct position
            final_audio = final_audio.overlay(audio, position=start_ms)
        
        return final_audio
    
    async def convert(self) -> None:
        """Main conversion process."""
        print(f"\n🎬 SRT to Voice Converter")
        print(f"{'='*50}\n")
        
        # Load subtitles
        self.load_subtitles()
        
        # Detect language
        lang = self.detect_language()
        voice = self.get_voice_for_language(lang)
        print(f"✓ Using voice: {voice}\n")
        
        # Generate all speech segments
        print(f"🎤 Generating speech for {len(self.subtitles)} segments...")
        segments = await self.generate_all_segments(voice)
        
        # Create synchronized audio
        final_audio = self.create_synchronized_audio(segments)
        
        # Export
        print(f"💾 Exporting to {self.output_file}...")
        final_audio.export(self.output_file, format='mp3', bitrate='192k')
        
        print(f"\n✅ Success! Audio saved to: {self.output_file}")
        print(f"   Duration: {len(final_audio)/1000:.1f} seconds")


async def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Convert SRT subtitle files to synchronized audio using AI text-to-speech.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage (auto-detect language)
  python srt_to_voice.py input.srt
  
  # Specify output file
  python srt_to_voice.py input.srt -o output.mp3
  
  # Specify language
  python srt_to_voice.py input.srt -l es
  
  # Use specific voice
  python srt_to_voice.py input.srt -v en-GB-SoniaNeural
  
  # List available voices
  edge-tts --list-voices
        """
    )
    
    parser.add_argument('srt_file', help='Path to the SRT subtitle file')
    parser.add_argument('-o', '--output', help='Output audio file path (default: same as input with .mp3)')
    parser.add_argument('-l', '--language', help='Language code (e.g., en, es, fr). Auto-detected if not specified.')
    parser.add_argument('-v', '--voice', help='Specific voice name to use (e.g., en-US-AriaNeural)')
    
    args = parser.parse_args()
    
    try:
        converter = SRTToVoiceConverter(
            srt_file=args.srt_file,
            output_file=args.output,
            language=args.language,
            voice=args.voice
        )
        await converter.convert()
    except Exception as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    asyncio.run(main())
