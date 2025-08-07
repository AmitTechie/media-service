"""
Audio Processing Service for text-to-speech generation
"""

import os
import uuid
from datetime import datetime
from typing import Optional
from google.cloud import texttospeech, storage
from app.config import bucket, GCS_BUCKET

class AudioProcessorService:
    def __init__(self):
        self.tts_client = texttospeech.TextToSpeechClient()
        self.storage_client = storage.Client()
        
        # Use the configured bucket from config
        self.bucket = bucket
        
        # Voice configurations for all supported languages
        self.voice_configs = {
            "en": {"language_code": "en-US", "name": "en-US-Neural2-F", "gender": texttospeech.SsmlVoiceGender.FEMALE},
            "hi": {"language_code": "hi-IN", "name": "hi-IN-Neural2-A", "gender": texttospeech.SsmlVoiceGender.MALE},
            "bn": {"language_code": "bn-IN", "name": "bn-IN-Neural2-A", "gender": texttospeech.SsmlVoiceGender.MALE},
            "mr": {"language_code": "mr-IN", "name": "mr-IN-Neural2-A", "gender": texttospeech.SsmlVoiceGender.MALE},
            "te": {"language_code": "te-IN", "name": "te-IN-Neural2-A", "gender": texttospeech.SsmlVoiceGender.MALE},
            "ta": {"language_code": "ta-IN", "name": "ta-IN-Neural2-A", "gender": texttospeech.SsmlVoiceGender.MALE},
            "gu": {"language_code": "gu-IN", "name": "gu-IN-Neural2-A", "gender": texttospeech.SsmlVoiceGender.MALE},
            "ur": {"language_code": "ur-IN", "name": "ur-IN-Neural2-A", "gender": texttospeech.SsmlVoiceGender.MALE},
            "kn": {"language_code": "kn-IN", "name": "kn-IN-Neural2-A", "gender": texttospeech.SsmlVoiceGender.MALE},
            "or": {"language_code": "or-IN", "name": "or-IN-Neural2-A", "gender": texttospeech.SsmlVoiceGender.MALE},
            "ml": {"language_code": "ml-IN", "name": "ml-IN-Neural2-A", "gender": texttospeech.SsmlVoiceGender.MALE},
            "pa": {"language_code": "pa-IN", "name": "pa-IN-Neural2-A", "gender": texttospeech.SsmlVoiceGender.MALE},
            "fr": {"language_code": "fr-FR", "name": "fr-FR-Neural2-A", "gender": texttospeech.SsmlVoiceGender.MALE},
            "es": {"language_code": "es-ES", "name": "es-ES-Neural2-A", "gender": texttospeech.SsmlVoiceGender.MALE},
            "de": {"language_code": "de-DE", "name": "de-DE-Neural2-A", "gender": texttospeech.SsmlVoiceGender.MALE},
            "zh": {"language_code": "cmn-CN", "name": "cmn-CN-Neural2-A", "gender": texttospeech.SsmlVoiceGender.MALE}
        }
        
        # Standard voice configurations as fallback
        self.standard_voice_configs = {
            "en": {"language_code": "en-US", "name": "en-US-Standard-A"},
            "hi": {"language_code": "hi-IN", "name": "hi-IN-Standard-A"},
            "bn": {"language_code": "bn-IN", "name": "bn-IN-Standard-A"},
            "mr": {"language_code": "mr-IN", "name": "mr-IN-Standard-A"},
            "te": {"language_code": "te-IN", "name": "te-IN-Standard-A"},
            "ta": {"language_code": "ta-IN", "name": "ta-IN-Standard-A"},
            "gu": {"language_code": "gu-IN", "name": "gu-IN-Standard-A"},
            "ur": {"language_code": "ur-IN", "name": "ur-IN-Standard-A"},
            "kn": {"language_code": "kn-IN", "name": "kn-IN-Standard-A"},
            "or": {"language_code": "or-IN", "name": None},
            "ml": {"language_code": "ml-IN", "name": "ml-IN-Standard-A"},
            "pa": {"language_code": "pa-IN", "name": "pa-IN-Standard-A"},
            "fr": {"language_code": "fr-FR", "name": "fr-FR-Standard-A"},
            "es": {"language_code": "es-ES", "name": "es-ES-Standard-A"},
            "de": {"language_code": "de-DE", "name": "de-DE-Standard-A"},
            "zh": {"language_code": "cmn-CN", "name": "cmn-CN-Standard-A"}
        }
    
    async def generate_and_upload_audio(self, text: str, language: str, voice_type: str, audio_id: str) -> str:
        """
        Generate audio from text and upload to cloud storage
        """
        try:
            # Generate audio
            audio_data = await self._generate_audio(text, language, voice_type)
            
            # Upload to cloud storage
            audio_url = await self._upload_audio_to_gcs(audio_data, audio_id, language)
            
            return audio_url
            
        except Exception as e:
            print(f"Error generating and uploading audio: {e}")
            raise
    
    async def _generate_audio(self, text: str, language: str, voice_type: str) -> bytes:
        """
        Generate audio from text using Google Cloud Text-to-Speech
        """
        try:
            if voice_type == "neural2":
                voice_config = self.voice_configs.get(language, self.voice_configs["en"])
            else:
                voice_config = self.standard_voice_configs.get(language, self.standard_voice_configs["en"])
            
            synthesis_input = texttospeech.SynthesisInput(text=text)
            
            # Voice selection
            if voice_type == "neural2":
                voice = texttospeech.VoiceSelectionParams(
                    language_code=voice_config["language_code"],
                    name=voice_config["name"],
                    ssml_gender=voice_config["gender"]
                )
            else:
                if voice_config["name"]:
                    voice = texttospeech.VoiceSelectionParams(
                        language_code=voice_config["language_code"],
                        name=voice_config["name"],
                        ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL
                    )
                else:
                    voice = texttospeech.VoiceSelectionParams(
                        language_code=voice_config["language_code"],
                        ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL
                    )
            
            # Audio configuration
            if voice_type == "neural2":
                audio_config = texttospeech.AudioConfig(
                    audio_encoding=texttospeech.AudioEncoding.MP3,
                    speaking_rate=0.85,
                    pitch=0.0,
                    effects_profile_id=["headphone-class-device"]
                )
            else:
                audio_config = texttospeech.AudioConfig(
                    audio_encoding=texttospeech.AudioEncoding.MP3,
                    speaking_rate=0.9,
                    pitch=0.0
                )
            
            response = self.tts_client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config
            )
            
            return response.audio_content
            
        except Exception as e:
            print(f"Error generating audio: {e}")
            # Fallback to English if voice not available
            if language != "en":
                print(f"Falling back to English voice for language: {language}")
                return await self._generate_audio(text, "en", voice_type)
            else:
                raise
    
    async def _upload_audio_to_gcs(self, audio_data: bytes, audio_id: str, language: str) -> str:
        """
        Upload audio file to Google Cloud Storage
        """
        try:
            filename = f"audio/{language}/{audio_id}.mp3"
            blob = self.bucket.blob(filename)
            
            # Upload the audio data
            blob.upload_from_string(
                audio_data,
                content_type="audio/mpeg"
            )
            
            # Return public URL
            return f"https://storage.googleapis.com/{self.bucket.name}/{filename}"
            
        except Exception as e:
            print(f"Error uploading audio to GCS: {e}")
            raise
    
    async def get_audio_info(self, audio_id: str) -> dict:
        """
        Get information about a generated audio file
        """
        try:
            # This would typically query a database for audio metadata
            # For now, return basic info
            return {
                "audio_id": audio_id,
                "status": "generated",
                "created_at": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error getting audio info: {e}")
            raise
    
    async def delete_audio(self, audio_id: str) -> bool:
        """
        Delete a generated audio file
        """
        try:
            # Find the audio file in storage
            blobs = self.bucket.list_blobs(prefix=f"audio/")
            for blob in blobs:
                if audio_id in blob.name:
                    blob.delete()
                    return True
            
            return False
            
        except Exception as e:
            print(f"Error deleting audio: {e}")
            return False

# Create service instance
audio_processor_service = AudioProcessorService() 