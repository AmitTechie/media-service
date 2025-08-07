"""
Text Processing Service for AI-powered text improvement and analysis
"""

import os
import anyio
from typing import Optional, Dict, Any

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("⚠️ python-dotenv not found. Install with: pip install python-dotenv")
except Exception as e:
    print(f"⚠️ Error loading .env file: {e}")

# Conditional imports for OpenAI
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("⚠️ OpenAI not available - using fallback methods")

class TextProcessorService:
    def __init__(self):
        # Initialize OpenAI if available
        if OPENAI_AVAILABLE:
            try:
                api_key = os.getenv("OPENAI_API_KEY")
                if api_key and api_key != "your_openai_api_key_here":
                    self.openai_client = OpenAI(api_key=api_key)
                    self.ai_available = True
                    print("✅ OpenAI initialized successfully for text processing")
                else:
                    print("⚠️ OPENAI_API_KEY not found or not properly set in environment variables")
                    print("Please check your .env file and make sure you've replaced 'your_openai_api_key_here' with your actual API key")
                    self.ai_available = False
            except Exception as e:
                print(f"⚠️ Failed to initialize OpenAI: {e}")
                self.ai_available = False
        else:
            self.ai_available = False
            print("⚠️ OpenAI not available - using fallback methods")
    
    async def improve_translation(self, translated_text: str, target_language: str, content_type: str = "general") -> str:
        """
        Improve translated text using AI for better naturalness and accuracy
        """
        if not self.ai_available:
            return self._improve_translation_fallback(translated_text, target_language, content_type)
        
        try:
            # Language-specific prompts for better improvement
            prompts = {
                "en": f"Improve this English text to make it more natural, clear, and engaging. Content type: {content_type}. Text: {translated_text}",
                "hi": f"इस हिंदी पाठ को और अधिक प्राकृतिक, स्पष्ट और आकर्षक बनाने के लिए सुधारें। सामग्री प्रकार: {content_type}। पाठ: {translated_text}",
                "bn": f"এই বাংলা পাঠকে আরও স্বাভাবিক, স্পষ্ট এবং আকর্ষণীয় করার জন্য উন্নত করুন। বিষয়বস্তুর ধরন: {content_type}। পাঠ: {translated_text}",
                "mr": f"हा मराठी मजकूर अधिक नैसर्गिक, स्पष्ट आणि आकर्षक बनवण्यासाठी सुधारा। सामग्री प्रकार: {content_type}। मजकूर: {translated_text}",
                "te": f"ఈ తెలుగు వచనాన్ని మరింత సహజమైన, స్పష్టమైన మరియు ఆకర్షణీయంగా చేయడానికి మెరుగుపరచండి. కంటెంట్ రకం: {content_type}। వచనం: {translated_text}",
                "ta": f"இந்த தமிழ் உரையை மேலும் இயற்கையான, தெளிவான மற்றும் கவர்ச்சிகரமாக மேம்படுத்துங்கள். உள்ளடக்க வகை: {content_type}। உரை: {translated_text}",
                "gu": f"આ ગુજરાતી ટેક્સ્ટને વધુ કુદરતી, સ્પષ્ટ અને આકર્ષક બનાવવા માટે સુધારો. સામગ્રી પ્રકાર: {content_type}। ટેક્સ્ટ: {translated_text}",
                "ur": f"اس اردو متن کو مزید فطری، واضح اور پرکشش بنانے کے لیے بہتر بنائیں۔ مواد کی قسم: {content_type}۔ متن: {translated_text}",
                "kn": f"ಈ ಕನ್ನಡ ಪಠ್ಯವನ್ನು ಹೆಚ್ಚು ನೈಸರ್ಗಿಕ, ಸ್ಪಷ್ಟ ಮತ್ತು ಆಕರ್ಷಕವಾಗಿಸಲು ಸುಧಾರಿಸಿ. ವಿಷಯದ ಪ್ರಕಾರ: {content_type}। ಪಠ್ಯ: {translated_text}",
                "or": f"ଏହି ଓଡ଼ିଆ ପାଠକୁ ଅଧିକ ସ୍ୱାଭାବିକ, ସ୍ପଷ୍ଟ ଏବଂ ଆକର୍ଷଣୀୟ କରିବା ପାଇଁ ସୁଧାରନ୍ତୁ। ବିଷୟବସ୍ତୁର ପ୍ରକାର: {content_type}। ପାଠ: {translated_text}",
                "ml": f"ഈ മലയാള വാചകത്തെ കൂടുതൽ സ്വാഭാവികവും വ്യക്തവും ആകർഷകവുമാക്കാൻ മെച്ചപ്പെടുത്തുക. ഉള്ളടക്ക തരം: {content_type}। വാചകം: {translated_text}",
                "pa": f"ਇਸ ਪੰਜਾਬੀ ਟੈਕਸਟ ਨੂੰ ਹੋਰ ਕੁਦਰਤੀ, ਸਪਸ਼ਟ ਅਤੇ ਆਕਰਸ਼ਕ ਬਣਾਉਣ ਲਈ ਸੁਧਾਰੋ। ਸਮੱਗਰੀ ਦੀ ਕਿਸਮ: {content_type}। ਟੈਕਸਟ: {translated_text}",
                "fr": f"Améliorez ce texte français pour le rendre plus naturel, clair et engageant. Type de contenu: {content_type}. Texte: {translated_text}",
                "es": f"Mejora este texto español para hacerlo más natural, claro y atractivo. Tipo de contenido: {content_type}. Texto: {translated_text}",
                "de": f"Verbessern Sie diesen deutschen Text, um ihn natürlicher, klarer und ansprechender zu machen. Inhaltstyp: {content_type}. Text: {translated_text}",
                "zh": f"改进这段中文文本，使其更加自然、清晰和吸引人。内容类型：{content_type}。文本：{translated_text}"
            }
            
            prompt = prompts.get(target_language, prompts["en"])
            
            response = await anyio.to_thread.run_sync(
                lambda: self.openai_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are an expert translator and language specialist. Improve the given text to make it more natural, clear, and engaging while maintaining the original meaning and context."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=1000,
                    temperature=0.7
                )
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"Error improving translation: {e}")
            return self._improve_translation_fallback(translated_text, target_language, content_type)
    
    async def improve_translation_chunked(self, translated_text: str, target_language: str, content_type: str = "general") -> str:
        """
        Improve long text by processing it in chunks for better results
        """
        if len(translated_text) <= 1000:
            return await self.improve_translation(translated_text, target_language, content_type)
        
        chunks = self._split_text_into_chunks(translated_text, 1000)
        improved_chunks = []
        
        for chunk in chunks:
            improved_chunk = await self.improve_translation(chunk, target_language, content_type)
            improved_chunks.append(improved_chunk)
        
        return await self._combine_chunks(improved_chunks, target_language)
    
    async def summarize_content(self, content: str, language: str = "en") -> str:
        """
        Generate a summary of the content using AI
        """
        if not self.ai_available:
            return self._create_fallback_summary(content, language)
        
        try:
            # Language-specific prompts for natural summaries
            prompts = {
                "en": f"Create a comprehensive summary of the following content that captures all the key points, main ideas, and important details:\n\n{content}\n\nSummary:",
                "hi": f"निम्नलिखित सामग्री का एक विस्तृत सारांश बनाएं जो सभी मुख्य बिंदुओं, प्रमुख विचारों और महत्वपूर्ण विवरणों को समाहित करें:\n\n{content}\n\nसारांश:",
                "bn": f"নিম্নলিখিত বিষয়বস্তুর একটি বিস্তৃত সারসংক্ষেপ তৈরি করুন যা সমস্ত মূল বিষয়, প্রধান ধারণা এবং গুরুত্বপূর্ণ বিবরণ ধারণ করে:\n\n{content}\n\nসারসংক্ষেপ:",
                "mr": f"खालील सामग्रीचा एक विस्तृत सारांश तयार करा जे सर्व मुख्य मुद्दे, प्रमुख कल्पना आणि महत्वाचे तपशील समाविष्ट करतात:\n\n{content}\n\nसारांश:",
                "te": f"కింది విషయం యొక్క విస్తృత సారాంశాన్ని సృష్టించండి, ఇది అన్ని ముఖ్యమైన అంశాలు, ప్రధాన ఆలోచనలు మరియు ముఖ్యమైన వివరాలను పట్టుకుంటుంది:\n\n{content}\n\nసారాంశం:",
                "ta": f"பின்வரும் உள்ளடக்கத்தின் விரிவான சுருக்கத்தை உருவாக்கவும், இது அனைத்து முக்கிய புள்ளிகள், முக்கிய கருத்துக்கள் மற்றும் முக்கியமான விவரங்களை பிடிக்கும்:\n\n{content}\n\nசுருக்கம்:",
                "gu": f"નીચેની સામગ્રીનો એક વિસ્તૃત સારાંશ બનાવો જે બધા મુખ્ય મુદ્દાઓ, મુખ્ય વિચારો અને મહત્વપૂર્ણ વિગતોને સમાવે છે:\n\n{content}\n\nસારાંશ:",
                "ur": f"مندرجہ ذیل مواد کا ایک جامع خلاصہ بنائیں جو تمام اہم نکات، اہم خیالات اور اہم تفصیلات شامل کریں:\n\n{content}\n\nخلاصہ:",
                "kn": f"ಕೆಳಗಿನ ವಿಷಯದ ವ್ಯಾಪಕ ಸಾರಾಂಶವನ್ನು ರಚಿಸಿ, ಇದು ಎಲ್ಲಾ ಪ್ರಮುಖ ಅಂಶಗಳು, ಮುಖ್ಯ ಆಲೋಚನೆಗಳು ಮತ್ತು ಮುಖ್ಯ ವಿವರಗಳನ್ನು ಹಿಡಿದಿಡುತ್ತದೆ:\n\n{content}\n\nಸಾರಾಂಶ:",
                "or": f"ନିମ୍ନଲିଖିତ ବିଷୟବସ୍ତୁର ଏକ ବିସ୍ତୃତ ସାରାଂଶ ସୃଷ୍ଟି କରନ୍ତୁ ଯାହା ସମସ୍ତ ମୁଖ୍ୟ ବିନ୍ଦୁ, ମୁଖ୍ୟ ଧାରଣା ଏବଂ ଗୁରୁତ୍ୱପୂର୍ଣ୍ଣ ବିବରଣୀ ଧରିଥାଏ:\n\n{content}\n\nସାରାଂଶ:",
                "ml": f"താഴെ പറയുന്ന ഉള്ളടക്കത്തിന്റെ ഒരു വ്യാപക സംഗ്രഹം സൃഷ്ടിക്കുക, ഇത് എല്ലാ പ്രധാന പോയിന്റുകൾ, പ്രധാന ആശയങ്ങൾ, പ്രധാന വിവരങ്ങൾ എന്നിവ പിടിച്ചെടുക്കുന്നു:\n\n{content}\n\nസംഗ്രഹം:",
                "pa": f"ਹੇਠਾਂ ਦਿੱਤੀ ਸਮੱਗਰੀ ਦਾ ਇੱਕ ਵਿਆਪਕ ਸਾਰਾਂਸ਼ ਬਣਾਓ ਜੋ ਸਾਰੇ ਮੁੱਖ ਬਿੰਦੂ, ਮੁੱਖ ਵਿਚਾਰ ਅਤੇ ਮਹੱਤਵਪੂਰਨ ਵੇਰਵੇ ਸ਼ਾਮਲ ਕਰਦੇ ਹਨ:\n\n{content}\n\nਸਾਰਾਂਸ਼:",
                "fr": f"Créez un résumé complet du contenu suivant qui capture tous les points clés, les idées principales et les détails importants:\n\n{content}\n\nRésumé:",
                "es": f"Cree un resumen completo del siguiente contenido que capture todos los puntos clave, las ideas principales y los detalles importantes:\n\n{content}\n\nResumen:",
                "de": f"Erstellen Sie eine umfassende Zusammenfassung des folgenden Inhalts, die alle wichtigen Punkte, Hauptideen und wichtigen Details erfasst:\n\n{content}\n\nZusammenfassung:",
                "zh": f"为以下内容创建一个全面的摘要，涵盖所有要点、主要想法和重要细节：\n\n{content}\n\n摘要："
            }
            
            prompt = prompts.get(language, prompts["en"])
            
            response = await anyio.to_thread.run_sync(
                lambda: self.openai_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are an expert content summarizer. Create comprehensive, detailed summaries that capture all important points and provide valuable insights. Let the summary length be natural based on the content complexity."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=800,
                    temperature=0.7
                )
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"Error summarizing content: {e}")
            return self._create_fallback_summary(content, language)
    
    async def check_appropriateness(self, text: str, language: str = "en") -> Dict[str, Any]:
        """
        Check if content is appropriate using AI moderation
        """
        if not self.ai_available:
            return self._simple_content_check(text)
        
        try:
            response = await anyio.to_thread.run_sync(
                lambda: self.openai_client.moderations.create(input=text)
            )
            
            results = response.results[0]
            
            # Define categories to check
            categories = {
                "hate": results.categories.hate,
                "hate_threatening": results.categories.hate_threatening,
                "self_harm": results.categories.self_harm,
                "sexual": results.categories.sexual,
                "sexual_minors": results.categories.sexual_minors,
                "violence": results.categories.violence,
                "violence_graphic": results.categories.violence_graphic
            }
            
            # Check if any category is flagged
            flagged_categories = [cat for cat, flagged in categories.items() if flagged]
            is_appropriate = len(flagged_categories) == 0
            
            return {
                "is_appropriate": is_appropriate,
                "flagged_categories": flagged_categories,
                "confidence_score": max(results.category_scores.values()) if not is_appropriate else 0.0,
                "reason": f"Flagged categories: {', '.join(flagged_categories)}" if flagged_categories else None
            }
            
        except Exception as e:
            print(f"Error checking appropriateness: {e}")
            return self._simple_content_check(text)
    
    def _improve_translation_fallback(self, translated_text: str, target_language: str, content_type: str) -> str:
        """Fallback method for translation improvement"""
        # Simple fallback - return original text with basic improvements
        return translated_text.strip()
    
    def _create_fallback_summary(self, content: str, language: str) -> str:
        """Fallback method for content summarization"""
        # Simple fallback - return first 200 characters
        return content[:200] + "..." if len(content) > 200 else content
    
    def _simple_content_check(self, text: str) -> Dict[str, Any]:
        """Simple fallback content appropriateness check"""
        # Basic keyword check
        inappropriate_keywords = ["hate", "violence", "sexual", "abuse"]
        text_lower = text.lower()
        
        found_keywords = [keyword for keyword in inappropriate_keywords if keyword in text_lower]
        
        return {
            "is_appropriate": len(found_keywords) == 0,
            "flagged_categories": found_keywords,
            "confidence_score": 0.5 if found_keywords else 0.0,
            "reason": f"Found keywords: {', '.join(found_keywords)}" if found_keywords else None
        }
    
    def _split_text_into_chunks(self, text: str, chunk_size: int) -> list[str]:
        """Split text into chunks for processing"""
        words = text.split()
        chunks = []
        current_chunk = []
        current_size = 0
        
        for word in words:
            if current_size + len(word) + 1 > chunk_size:
                if current_chunk:
                    chunks.append(" ".join(current_chunk))
                    current_chunk = [word]
                    current_size = len(word)
                else:
                    # Single word is too long, add it anyway
                    chunks.append(word)
            else:
                current_chunk.append(word)
                current_size += len(word) + 1
        
        if current_chunk:
            chunks.append(" ".join(current_chunk))
        
        return chunks
    
    async def _combine_chunks(self, chunks: list[str], target_language: str) -> str:
        """Combine improved chunks back into coherent text"""
        # Simple combination - join with spaces
        return " ".join(chunks)

# Create service instance
text_processor_service = TextProcessorService() 