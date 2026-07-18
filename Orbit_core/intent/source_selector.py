"""
Selects appropriate information source based on query type
"""
from Orbit_core.actions.advanced_desktop import AdvancedDesktopControl
from Orbit_core.actions.wikipedia import WikipediaAction
from Orbit_core.actions.weather import WeatherAction
from Orbit_core.actions.desktop import DesktopAction
from Orbit_core.actions.schedule_action import ScheduleAction
from Orbit_core.actions.translation import TranslationService
from Orbit_core.actions.productivity_ai import ProductivityAI
from Orbit_core.actions.document_processor import DocumentProcessor
from Orbit_core.actions.screen_time_tracker import ScreenTimeTracker
from Orbit_core.actions.youtube_music import YouTubeMusicService
from Orbit_core.actions.communication import CommunicationService
from Orbit_core.actions.email_voice_assistant import EmailVoiceAssistant
from Orbit_core.memory.personality_core import MemoryPersonalityCore
from typing import List, Dict, Generator
from pathlib import Path
import re
import json
from datetime import datetime
import time

class SourceSelector:
    def __init__(self, llm_router, settings):
        self.llm = llm_router
        self.settings = settings
        
        # Initialize action handlers with settings
        self.wikipedia = WikipediaAction(settings)
        self.weather = WeatherAction(settings)
        self.desktop = DesktopAction(settings)
        self.scheduler = ScheduleAction(settings)
        self.advanced_desktop = AdvancedDesktopControl(settings)
        
        # Phase 2: Communication handler
        self.communication = CommunicationService(settings)
        
        # Email Voice Assistant (voice-controlled email operations)
        self.email_assistant = EmailVoiceAssistant(self.communication, llm_router, settings)
        
        # Phase 3: AI & Productivity handlers
        self.translation = TranslationService(settings)
        self.productivity_ai = ProductivityAI(settings=settings, llm_client=llm_router, memory_core=None)  # Will set after memory_core init
        self.document_processor = DocumentProcessor(settings)
        self.screen_time_tracker = ScreenTimeTracker(settings)
        
        # Phase 4: YouTube Music handler
        self.youtube_music = YouTubeMusicService(settings)
        
        # Memory & Personality Core (Safety, emotion detection, long-term memory)
        self.memory_core = MemoryPersonalityCore(
            db_path=str(settings.DB_PATH),
            llm_client=llm_router,
            communication_service=self.communication
        )
        
        # Update ProductivityAI with memory_core after initialization
        self.productivity_ai.memory_core = self.memory_core
        
        # Fast response cache for common queries
        self.fast_responses = {
            'hi': "Hello! I'm Orbit.",
            'hello': "Hi there!",
            'how are you': "I'm working perfectly!",
            'what can you do': "I can search Wikipedia, check weather, open apps, and more!",
            'thanks': "You're welcome!",
            'thank you': "Happy to help!",
            'bye': "Goodbye!",
            'what is ai': "AI is artificial intelligence - computer systems that can learn.",
            'what is artificial intelligence': "Computer systems that can perform tasks requiring human intelligence."
        }

    def classify_intent(self, query: str) -> str:
        query_lower = query.lower().strip()
        
        # PRIORITY 1: Check for SCHEDULED desktop commands FIRST (before immediate desktop)
        # Timed desktop actions (open X in Y seconds/minutes/hours) 
        if (' in ' in query_lower and ('second' in query_lower or 'minute' in query_lower or 'hour' in query_lower)):
            if any(cmd in query_lower for cmd in ['open', 'launch', 'start']):
                return 'schedule'
        
        # Timed actions with "at" (open X at Y PM/AM)
        if (' at ' in query_lower and (' pm' in query_lower or ' am' in query_lower)):
            if any(cmd in query_lower for cmd in ['open', 'launch', 'start']):
                return 'schedule'
        
        # PRIORITY 2: Phase 4 - YouTube Music (check before Phase 3 to avoid conflicts)
        youtube_music_keywords = [
            'play music', 'play song', 'play track', 'play artist',
            'search music', 'search song', 'find song', 'find music',
            'pause music', 'pause song', 'resume music', 'continue music',
            'next song', 'previous song', 'skip song', 'skip track',
            'volume up', 'volume down', 'set volume', 'increase volume', 'decrease volume',
            'add to queue', 'clear queue', 'shuffle queue', 'show queue', 'view queue',
            'create playlist', 'show playlists', 'my playlists', 'list playlists',
            'recommend music', 'music suggestions', 'suggest songs',
            'happy music', 'sad music', 'workout music', 'chill music', 'focus music',
            'energetic music', 'relaxed music', 'party music',
            'what\'s playing', 'current song', 'music status', 'now playing'
        ]
        
        # Check for specific patterns first
        if query_lower.startswith('play ') and not any(word in query_lower for word in ['video', 'movie', 'game']):
            return 'youtube_music'
        
        if any(keyword in query_lower for keyword in youtube_music_keywords):
            return 'youtube_music'
        
        # PRIORITY 3: LLM-Powered Memory Core (NO HARDCODING!)
        # The LLM will dynamically parse the user's intent into structured commands
        memory_keywords = [
            'remember', 'recall', 'what is my', 'what did i say', 'what do you know about',
            'what is my name', 'my name is', 'my favorite',
            'forget', 'delete my', 'clear my memory'
        ]
        if any(keyword in query_lower for keyword in memory_keywords):
            return 'memory_core'
        
        # PRIORITY 3.4: Scheduling & Reminders (must be BEFORE health checks)
        schedule_patterns = [
            # Complete scheduling commands with time
            'remind me to' in query_lower and (
                ' at ' in query_lower or ' pm' in query_lower or ' am' in query_lower or ' tomorrow' in query_lower or ' in ' in query_lower
            ),
            # Step 1: "remind me to" without time
            query_lower.startswith('remind me to') and not (
                ' at ' in query_lower or ' pm' in query_lower or ' am' in query_lower or ' tomorrow' in query_lower or ' in ' in query_lower
            ),
            # Other explicit scheduling
            ('schedule' in query_lower and (' at ' in query_lower or ' pm' in query_lower or ' am' in query_lower)),
            'set alarm' in query_lower,
            ('set reminder' in query_lower and (' at ' in query_lower or ' pm' in query_lower or ' am' in query_lower))
        ]
        if any(schedule_patterns):
            return 'schedule'

        # PRIORITY 3.5: Health & Lifestyle (LLM-Powered)
        health_keywords = [
            'log water', 'i drank', 'drank water', 'drink water',
            'log my sleep', 'i slept for', 'slept', 'sleep',
            'log exercise', 'i went for a run', 'i exercised', 'workout',
            'health summary', 'how am i doing', 'my health',
            'start meditation', 'meditation timer', 'check my stress',
            'log', 'bottle of water', 'cup of water', 'glass of water',
            'went for', 'went to gym', 'went running'
        ]
        if any(keyword in query_lower for keyword in health_keywords):
            return 'health'
        
        # PRIORITY 2.5: Phase 2 - Communication Features
        # Check Email Voice Assistant first (handles voice-controlled email workflow)
        # Use word boundary matching to catch variations like "email" vs "emails"
        email_voice_patterns = [
            r'\bcheck.{0,5}email',  # check email, check my email(s), check the email
            r'\bread.{0,5}email',   # read email, read my emails, etc.
            r'\bnew.{0,5}email',    # new email, new emails
            r'\bunread.{0,5}email', # unread email, unread emails
            r'\bany.{0,5}email',    # any email, any emails
            r'\breply\b',           # reply (exact word)
            r'\breply to\b',        # reply to
            r'\bsend reply\b',      # send reply
            r'\banswer.{0,5}email', # answer email
            r'\brespond to\b',      # respond to
            r'\bcompose.{0,5}email',# compose email
            r'\bsend email\b',      # send email
            r'\bwrite.{0,5}email',  # write email
            r'\bhow many.{0,5}email',# how many emails
        ]
        if any(re.search(pattern, query_lower) for pattern in email_voice_patterns):
            # Check if we're in an active email conversation
            if self.email_assistant.state['mode'] != 'idle' or self.email_assistant.state['pending_send']:
                return 'email_voice'
            # New email command
            return 'email_voice'
        
        # Other communication features (Telegram, SMS, notifications, etc.)
        communication_keywords = [
            'priority email', 'urgent email', 'important email',
            'summarize email', 'email summary',
            'action item', 'extract action',
            'send telegram', 'telegram message',
            'send sms', 'text message',
            'notification', 'notify me', 'send notification',
            'mark as read', 'mark email',
            'auto reply', 'automatic reply'
        ]
        if any(keyword in query_lower for keyword in communication_keywords):
            return 'communication'
        
        # PRIORITY 3: Phase 3 - AI & Productivity Features
        # Translation patterns
        translation_keywords = [
            'translate', 'translation', 'what language is', 'detect language',
            'say in', 'how do you say', 'spanish for', 'french for', 'german for'
        ]
        if any(keyword in query_lower for keyword in translation_keywords):
            return 'translation'
        
        # Task prediction & smart reminders
        task_prediction_keywords = [
            'predict next task', 'what should i do next', 'suggest task',
            'optimize schedule', 'optimize my schedule', 'improve schedule'
        ]
        if any(keyword in query_lower for keyword in task_prediction_keywords):
            return 'productivity_ai'
        
        # Document organization patterns
        doc_organization_keywords = [
            'organize documents', 'organize files by date', 'organize files by type',
            'process csv', 'analyze csv', 'analyse csv',
            'generate report', 'create report'
        ]
        
        # Summarization patterns (separate check to catch any "summarize/summarise")
        if 'summarize' in query_lower or 'summarise' in query_lower:
            return 'document_processor'
        
        if any(keyword in query_lower for keyword in doc_organization_keywords):
            return 'document_processor'
        
        # Screen time tracking patterns
        screen_time_keywords = [
            'screen time', 'track screen time', 'how long have i worked',
            'daily report', 'weekly report', 'take a break', 'break suggestion'
        ]
        if any(keyword in query_lower for keyword in screen_time_keywords):
            return 'screen_time_tracker'
        
        # PRIORITY 3: Advanced Desktop Control (Phase 2 Features)
        advanced_desktop_keywords = [
            'screenshot', 'capture screen', 'record screen', 'start recording',
            'organize downloads', 'clean downloads', 'list windows', 'show windows',
            'focus window', 'switch to window', 'run macro', 'execute macro',
            'create folder', 'make directory', 'delete file', 'move file'
        ]
        if any(keyword in query_lower for keyword in advanced_desktop_keywords):
            return 'advanced_desktop'
        
        # PRIORITY 3: Immediate desktop control (no time specified)
        desktop_patterns = ['open ', 'launch ', 'start ', 'close ', 'run ']
        if any(query_lower.startswith(pattern) for pattern in desktop_patterns):
            return 'desktop'
        
        # Weather detection
        weather_words = ['weather', 'temperature', 'forecast', 'rain', 'sunny', 'climate', 'hot', 'cold']
        if any(word in query_lower for word in weather_words):
            return 'weather'
        
        # Math/Calculator detection - BEFORE Wikipedia to avoid "what is 5+5" going to Wiki
        math_indicators = ['+', '-', '*', '/', 'x', '×', '÷', 'calculate', 'compute', 'math']
        # Check for math operators or explicit calculation requests
        has_math = any(indicator in query_lower for indicator in math_indicators)
        # Also check for number patterns like "what is 5 plus 5"
        number_words = ['plus', 'minus', 'times', 'divided', 'multiply', 'add', 'subtract']
        has_number_words = any(word in query_lower for word in number_words)
        
        if has_math or has_number_words:
            # This is a math question, send to LLM not Wikipedia
            return 'llm'
        
        # Wikipedia detection - only for specific question patterns (AFTER math check)
        # Exclude queries that are likely factual questions answerable by LLM
        wiki_patterns = ['who is ', 'tell me about ', 'information about ']
        
        # Only send to Wikipedia if it's clearly about a person, place, or specific topic
        # NOT for generic "what is" questions that might be math or definitions
        if any(query_lower.startswith(pattern) for pattern in wiki_patterns):
            # Additional check: avoid Wikipedia for short queries that might be commands
            if len(query_lower.split()) >= 3:  # At least 3 words to be a real Wiki query
                return 'wikipedia'
        
        # Let LLM handle most "what is" questions instead of Wikipedia
        # Wikipedia is now only for explicit biographical/informational queries
        
        # (moved schedule detection above health)
        
        # Desktop - immediate actions without time
        desktop_indicators = ['open', 'launch', 'start', 'close']
        if any(indicator in query_lower for indicator in desktop_indicators):
            return 'desktop'
        
        # Advanced desktop - very specific
        advanced_desktop_indicators = ['take screenshot', 'organize downloads', 'lock computer', 'lock device']
        if any(indicator in query_lower for indicator in advanced_desktop_indicators):
            return 'advanced_desktop'
        
        # DEFAULT: Everything else goes to LLM for natural conversation
        return 'llm'
    
    def process(self, query: str, context: List[Dict] = None) -> Generator[str, None, None]:
        """Process query and yield response chunks."""
        query_lower = query.lower().strip()
        
        # ==================== PERSONALITY & SAFETY PRE-FILTER ====================
        # Phase 0: Safety and Emotion Detection Layer
        # This layer intercepts dangerous situations and emotional states BEFORE intent classification
        
        # 1. Check for Danger (HIGHEST PRIORITY)
        danger = self.memory_core.detect_danger(query_lower)
        if danger:
            yield self.memory_core.handle_emergency(danger['category'], query)
            return  # Stop all other processing - this is critical
        
        # 2. Check for Profanity
        profanity_response = self.memory_core.handle_profanity(query_lower)
        if profanity_response:
            yield profanity_response
            return  # Stop further processing - respond calmly and don't execute the command
        
        # 3. Check for Stress/Emotional Distress
        stress_response = self.memory_core.detect_stress(query_lower)
        if stress_response:
            yield stress_response
            # Don't return here - allow the command to continue if they still asked for something
            # e.g., "I'm so stressed, play some music" should still play music
        
        # ==================== END PERSONALITY & SAFETY PRE-FILTER ====================
        
        # Check for pending schedule task FIRST (highest priority after safety)
        if self.scheduler.pending_task:
            yield self._handle_schedule(query)
            return
        
        # Check fast cache
        if query_lower in self.fast_responses:
            yield self.fast_responses[query_lower]
            return
        
        intent = self.classify_intent(query)
        
        try:
            if intent == 'weather':
                yield self._handle_weather(query)
            
            elif intent == 'wikipedia':
                yield self._handle_wikipedia(query)
            
            elif intent == 'email_voice':
                yield self._handle_email_voice(query)
            
            elif intent == 'communication':
                yield self._handle_communication(query)
            
            elif intent == 'translation':
                yield self._handle_translation(query)
            
            elif intent == 'productivity_ai':
                yield self._handle_productivity_ai(query)
            
            elif intent == 'document_processor':
                yield self._handle_document_processor(query)
            
            elif intent == 'screen_time_tracker':
                yield self._handle_screen_time_tracker(query)
            
            elif intent == 'youtube_music':
                yield self._handle_youtube_music(query)
            
            elif intent == 'memory_core':
                # Use 'yield from' because this handler will call the LLM
                yield from self._handle_llm_memory(query)
            
            elif intent == 'health':
                # Use 'yield from' because this handler will call the LLM
                yield from self._handle_llm_health(query)
            
            elif intent == 'advanced_desktop':
                yield self._handle_advanced_desktop(query)
            
            elif intent == 'desktop':
                yield self._handle_desktop(query)
            
            elif intent == 'schedule':
                yield self._handle_schedule(query)
            
            else:  # llm
                # Smart fallback: Use memory core's fallback if LLM fails
                try:
                    yield from self.llm.generate(query, context)
                except Exception as llm_error:
                    print(f"⚠️ LLM Error: {llm_error}, using fallback response.")
                    yield self.memory_core.get_fallback_response()
        
        except Exception as e:
            yield f"Error: {str(e)}"

    def _handle_weather(self, query: str) -> str:
        location = None
        query_lower = query.lower()
        if ' in ' in query_lower:
            location = query_lower.split(' in ')[-1].strip('?.,')
        elif ' for ' in query_lower:
            location = query_lower.split(' for ')[-1].strip('?.,')
        return self.weather.get_weather(location)

    def _handle_wikipedia(self, query: str) -> str:
        search_term = query
        query_lower = query.lower()
        for prefix in ['who is ', 'what is ', 'tell me about ', 'information about ', 'define ', 'explain ']:
            if query_lower.startswith(prefix):
                search_term = query[len(prefix):].strip('?.,')
                break
        return self.wikipedia.search(search_term)

    def _handle_desktop(self, query: str) -> str:
        return self.desktop.execute(query)
    
    def _handle_advanced_desktop(self, query: str) -> str:
        return self.advanced_desktop.execute(query)

    def _handle_schedule(self, query: str) -> str:
        task_data = self.scheduler.schedule(query)
        if isinstance(task_data, str):
            return task_data
        
        scheduled_time = task_data['scheduled_time']
        task = task_data['task']
        time_until = scheduled_time - datetime.now()
        
        # Schedule the task using threading for any future time
        if time_until.total_seconds() > 0:
            import threading
            
            def execute_later():
                import time
                time.sleep(time_until.total_seconds())
                
                if re.search(r'(?:open|launch|start)\s+.+', task.lower()):
                    desktop_response = self.desktop.execute(task)
                    print(f"\n🤖 orbit: Scheduled task executed! {desktop_response}\n")
                else:
                    print(f"\n🤖 orbit: Reminder - {task}\n")
            
            # Start the timer thread
            timer_thread = threading.Thread(target=execute_later, daemon=True)
            timer_thread.start()
            
            time_str = scheduled_time.strftime("%I:%M %p on %B %d")
            return f"Got it! I'll execute '{task}' at {time_str}."
        else:
            return "That time has already passed. Please specify a future time."
    
    # ==================== PHASE 2: COMMUNICATION HANDLERS ====================
    
    def _handle_email_voice(self, query: str) -> str:
        """Handle voice-controlled email operations with conversation state"""
        return self.email_assistant.process_voice_command(query)
    
    def _handle_communication(self, query: str) -> str:
        """Handle communication requests (emails, messaging, notifications)"""
        return self.communication.execute(query)
    
    # ==================== PHASE 3: AI & PRODUCTIVITY HANDLERS ====================
    
    def _handle_translation(self, query: str) -> str:
        """Handle translation requests"""
        query_lower = query.lower()
        
        # Detect language pattern
        if 'what language' in query_lower or 'detect language' in query_lower:
            # Extract text after "is" or last quote
            text = query.split('is')[-1].strip(' "\'?.,')
            result = self.translation.detect_language(text)
            if isinstance(result, dict):
                if 'error' in result:
                    return result['error']
                lang_name = result.get('language_name', result.get('language_code', 'unknown'))
                return f"Detected language: {lang_name}"
            return str(result)
        
        # Translation pattern: "translate X to Y"
        if 'translate' in query_lower:
            if ' to ' in query_lower:
                parts = query_lower.split(' to ')
                target_lang = parts[-1].strip(' ?.,')
                text_part = parts[0].replace('translate', '').strip(' "\'')
                result = self.translation.translate_text(text_part, target_lang=target_lang)
            else:
                text = query.replace('translate', '', 1).strip(' "\'?.,')
                result = self.translation.translate_text(text)
            
            if isinstance(result, dict):
                if 'error' in result:
                    return result['error']
                return result.get('translated_text', str(result))
            return str(result)
        
        # "Say X in Y" or "how do you say X in Y"
        if ' in ' in query_lower:
            parts = query_lower.split(' in ')
            target_lang = parts[-1].strip(' ?.,')
            text = parts[0].replace('how do you say', '').replace('say', '').strip(' "\'')
            result = self.translation.translate_text(text, target_lang=target_lang)
            if isinstance(result, dict):
                if 'error' in result:
                    return result['error']
                return result.get('translated_text', str(result))
            return str(result)
        
        return "I can translate text between languages. Try: 'translate hello to spanish'"
    
    def _handle_productivity_ai(self, query: str) -> str:
        """Handle productivity AI requests"""
        query_lower = query.lower()
        
        # Task prediction
        if 'predict' in query_lower or 'what should i do' in query_lower or 'suggest task' in query_lower:
            result = self.productivity_ai.predict_next_task()
            if isinstance(result, dict):
                if 'error' in result:
                    return result['error']
                if 'prediction' in result:
                    conf = result.get('confidence', 0)
                    return f"Task prediction: {result['prediction']} (confidence: {int(conf*100)}%)"
                return str(result)
            return str(result)
        
        # Schedule optimization
        if 'optimize schedule' in query_lower or 'improve schedule' in query_lower:
            result = self.productivity_ai.optimize_schedule()
            if isinstance(result, dict):
                if 'error' in result:
                    return result['error']
                if 'message' in result:
                    return result['message']
                return str(result)
            return str(result)
        
        return "I can predict your next task or optimize your schedule. Try: 'predict next task'"
    
    def _handle_document_processor(self, query: str) -> str:
        """Handle document processing requests"""
        query_lower = query.lower()
        
        # Document organization
        if 'organize' in query_lower:
            if 'by date' in query_lower:
                path = self.settings.DOCUMENTS_DIR
                return self.document_processor.organize_documents_by_date(path)
            elif 'by type' in query_lower:
                path = self.settings.DOCUMENTS_DIR
                return self.document_processor.organize_documents_by_type(path)
            else:
                # Default to type organization
                path = self.settings.DOCUMENTS_DIR
                return self.document_processor.organize_documents_by_type(path)
        
        # Document summarization
        if 'summarize' in query_lower or 'summarise' in query_lower:
            import re
            
            # Voice-friendly commands
            if 'latest' in query_lower or 'most recent' in query_lower or 'newest' in query_lower:
                # "summarize latest pdf" or "summarize most recent document"
                file_type = None
                if 'pdf' in query_lower:
                    file_type = 'pdf'
                elif 'text' in query_lower or 'txt' in query_lower:
                    file_type = 'txt'
                elif 'csv' in query_lower:
                    file_type = 'csv'
                
                result = self.document_processor.summarize_document(filename=None, file_type=file_type)
            
            # Check for quoted path (text mode)
            elif re.search(r'["\'](.+?)["\']', query):
                quoted_match = re.search(r'["\'](.+?)["\']', query)
                file_path = quoted_match.group(1)
                result = self.document_processor.summarize_document(file_path=file_path)
            
            # Check for full path (contains : or \ or /)
            elif any(char in query for char in [':', '\\', '/']):
                words = query.split()
                file_path = None
                for i, word in enumerate(words):
                    if ':' in word or '\\' in word or '/' in word:
                        file_path = ' '.join(words[i:]).strip(' "\'?.,')
                        break
                if file_path:
                    result = self.document_processor.summarize_document(file_path=file_path)
                else:
                    return "Could not extract file path from command"
            
            # Voice-friendly: extract filename from natural speech
            else:
                # Remove command words to get filename
                filename_words = query_lower
                for remove_word in ['summarize', 'summarise', 'document', 'file', 'pdf', 'the', 'this', 'called', 'named']:
                    filename_words = filename_words.replace(remove_word, ' ')
                
                filename = filename_words.strip()
                
                # Detect file type from query
                file_type = None
                if 'pdf' in query_lower:
                    file_type = 'pdf'
                elif 'text' in query_lower or 'txt' in query_lower:
                    file_type = 'txt'
                elif 'csv' in query_lower:
                    file_type = 'csv'
                
                if filename:
                    result = self.document_processor.summarize_document(filename=filename, file_type=file_type)
                else:
                    # No filename - get most recent
                    result = self.document_processor.summarize_document(file_type=file_type)
            
            # Format response
            if isinstance(result, dict):
                if 'error' in result:
                    error_msg = result['error']
                    if 'suggestion' in result:
                        error_msg += f"\n{result['suggestion']}"
                    return error_msg
                # Format the response
                return f"Document Summary:\n  File: {Path(result.get('file', 'Unknown')).name}\n  Type: {result.get('type', 'Unknown')}\n  Size: {result.get('size', 'Unknown')}\n\nSummary:\n{result.get('summary', 'No summary available')}"
            return str(result)
        
        # CSV processing
        if 'process csv' in query_lower or 'analyze csv' in query_lower or 'analyse csv' in query_lower:
            import re
            
            # Try to find quoted path first
            quoted_match = re.search(r'["\'](.+?)["\']', query)
            if quoted_match:
                file_path = quoted_match.group(1)
            else:
                words = query.split()
                file_path = None
                for i, word in enumerate(words):
                    # If word looks like a path
                    if ':' in word or '\\' in word or '/' in word or word.endswith('.csv'):
                        file_path = ' '.join(words[i:]).strip(' "\'?.,')
                        break
                    if word.lower() in ['csv', 'file']:
                        if i + 1 < len(words):
                            potential_path = ' '.join(words[i+1:]).strip(' "\'?.,')
                            if ':' in potential_path or '\\' in potential_path or '/' in potential_path or '.csv' in potential_path:
                                file_path = potential_path
                                break
            
            if file_path:
                result = self.document_processor.process_csv(file_path)
                if isinstance(result, dict):
                    if 'error' in result:
                        return result['error']
                    # Format the response
                    return f"CSV Analysis:\n  File: {result.get('file', 'Unknown')}\n  Rows: {result.get('rows', 0)}\n  Columns: {result.get('columns', 0)}\n  Column Names: {', '.join(result.get('column_names', []))}\n  Size: {result.get('size', 'Unknown')}"
                return str(result)
            return "Please specify a CSV file to process. Example: 'analyze csv C:\\path\\to\\data.csv'"
        
        # Report generation
        if 'generate report' in query_lower or 'create report' in query_lower:
            data = {"timestamp": "now", "status": "complete"}
            result = self.document_processor.generate_report(data, report_type='summary')
            if isinstance(result, dict):
                if 'error' in result:
                    return result['error']
                return f"Report Generated:\n  Title: {result.get('title', 'Report')}\n  Type: {result.get('type', 'summary')}\n  Generated: {result.get('generated_at', 'now')}"
            return str(result)
        
        return "I can organize documents, summarize files, or process CSV data. Try: 'organize documents by type'"
    
    def _handle_screen_time_tracker(self, query: str) -> str:
        """Handle screen time tracking requests"""
        query_lower = query.lower()
        
        # Start tracking
        if 'track screen time' in query_lower or 'start tracking' in query_lower:
            result = self.screen_time_tracker.start_tracking()
            if isinstance(result, dict):
                if 'error' in result:
                    return result['error']
                return result.get('message', 'Screen time tracking started')
            return str(result)
        
        # Stop tracking
        if 'stop tracking' in query_lower:
            return self.screen_time_tracker.stop_tracking()
        
        # Daily report
        if 'daily report' in query_lower:
            return self.screen_time_tracker.get_daily_report()
        
        # Weekly report
        if 'weekly report' in query_lower:
            result = self.screen_time_tracker.get_weekly_report()
            if isinstance(result, dict):
                if 'error' in result:
                    return result['error']
                return str(result)
            return str(result)
        
        # Break suggestion
        if 'break' in query_lower or 'take a break' in query_lower:
            result = self.screen_time_tracker.suggest_break()
            if isinstance(result, dict):
                if 'error' in result:
                    return result['error']
                return result.get('message', str(result))
            return str(result)
        
        return "I can track your screen time and suggest breaks. Try: 'track screen time' or 'daily report'"
    
    def _handle_youtube_music(self, query: str) -> str:
        """Handle YouTube Music commands - Phase 4 (14 features)"""
        try:
            # Use the built-in process_command method that handles all 14 features
            result = self.youtube_music.process_command(query)
            return result
        except Exception as e:
            return f"\u274c YouTube Music error: {str(e)}"
    
    def _handle_llm_memory(self, query: str) -> Generator[str, None, None]:
        """
        Handles memory operations by using the LLM to parse the user's intent
        into a structured JSON command. NO HARDCODING - fully dynamic!
        
        The LLM acts as our Natural Language Understanding (NLU) engine,
        converting conversational requests into database operations.
        """
        user_id = "default_user"  # Placeholder for future multi-user support
        print(f"\n[Memory Core] Processing query with LLM: '{query}'")

        # This "meta-prompt" instructs the LLM to act as our NLU engine
        system_prompt = f"""
You are a memory controller. Your job is to analyze the user's request and convert it into a structured JSON command.
You must not answer the user. You must only output a single, valid JSON object.

The user's identity is: {user_id}
The current category should be 'user_facts'.

JSON Output Format:
{{
  "action": "store" | "retrieve" | "delete" | "summary" | "none",
  "category": "user_facts" | "user_profile" | "user_notes" | null,
  "key": "machine-readable-key" | null,
  "value": "the-value-to-store" | null
}}

User Request Analysis:
1.  **Intent ("action"):**
    - "remember that...", "my name is..." -> "store"
    - "what is my...", "what did I say..." -> "retrieve"
    - "forget...", "delete my..." -> "delete"
    - "what do you know about me", "recall all" -> "summary"
    - If it's a general question (e.g., "who is albert einstein"), set action to "none".
2.  **Key ("key"):**
    - Convert the topic into a machine-readable key (e.g., "my car's color" -> "car_color").
    - For simple notes ("remember this..."), key can be null.
3.  **Value ("value"):**
    - The specific piece of information to store. Null for "retrieve" or "delete".

Examples:
User: "remember that my car is blue"
JSON: {{ "action": "store", "category": "user_facts", "key": "car_color", "value": "blue" }}

User: "my name is Dev"
JSON: {{ "action": "store", "category": "user_profile", "key": "name", "value": "Dev" }}

User: "what is my car's color?"
JSON: {{ "action": "retrieve", "category": "user_facts", "key": "car_color", "value": null }}

User: "what do you remember about me"
JSON: {{ "action": "summary", "category": null, "key": null, "value": null }}

User: "forget my car's color"
JSON: {{ "action": "delete", "category": "user_facts", "key": "car_color", "value": null }}

User: "who is albert einstein"
JSON: {{ "action": "none", "category": null, "key": null, "value": null }}
"""
        
        # We call the LLM to get the JSON command
        llm_response_json = ""
        try:
            # We don't stream this part, we need the full JSON object
            full_response = ""
            for chunk in self.llm.generate(prompt=query, context=[{"role": "system", "content": system_prompt}]):
                full_response += chunk
            
            # Extract the JSON from the LLM's response
            match = re.search(r'\{.*\}', full_response, re.DOTALL)
            if not match:
                print(f"[Memory Core] LLM did not return valid JSON: {full_response}")
                # Fallback to general LLM
                yield from self.llm.generate(query, context=[])
                return

            llm_response_json = match.group(0)
            # Make JSON robust against Python-likes from mocks/LLM
            llm_response_json = (
                llm_response_json
                .replace("None", "null")
                .replace("True", "true")
                .replace("False", "false")
            )
            command_data = json.loads(llm_response_json)
            action = command_data.get("action")
            category = command_data.get("category")
            key = command_data.get("key")
            value = command_data.get("value")

            print(f"[Memory Core] LLM generated command: {command_data}")

            # Now, execute the command parsed by the LLM
            if action == "store":
                if not key:  # If LLM didn't find a key, store as a general note
                    key = f"note_{int(time.time())}"
                    category = "user_notes"
                response = self.memory_core.remember(user_id, category, key, value)
                yield response
            
            elif action == "retrieve":
                if not key:
                    yield "What did you want to know?"
                    return
                response = self.memory_core.recall(user_id, category, key)
                if "I don't remember" in response:
                    # If not in DB, ask LLM for a general answer as a fallback
                    yield from self.llm.generate(query, context=[])
                else:
                    yield response
            
            elif action == "delete":
                if not key:
                    yield "What did you want me to forget?"
                    return
                response = self.memory_core.forget(user_id, category, key)
                yield response

            elif action == "summary":
                response = self.memory_core.get_user_summary(user_id)
                yield response
            
            else:  # action == "none" or other
                # The LLM decided it's not a memory command, so pass it to the general LLM
                print("[Memory Core] LLM classified as 'none'. Passing to general chat.")
                yield from self.llm.generate(query, context=[])

        except json.JSONDecodeError:
            print(f"[Memory Core] Error decoding LLM JSON: {llm_response_json}")
            yield "I had a problem with my memory circuit. Please try again."
        except Exception as e:
            print(f"[Memory Core] Error in handle_llm_memory: {e}")
            yield "I'm sorry, I ran into an error trying to process that."
    
    def _handle_llm_health(self, query: str) -> Generator[str, None, None]:
        """
        Handles health commands by using the LLM to parse the user's intent
        into a structured JSON command. NO HARDCODING.
        """
        print(f"\n[Health Core] Processing query with LLM: '{query}'")

        # This "meta-prompt" instructs the LLM to act as our NLU engine.
        system_prompt = f"""
You are a health data parser. Your job is to analyze the user's request and convert it into a structured JSON command.
You must not answer the user. You must only output a single, valid JSON object.
Today's date is: {datetime.now().strftime('%Y-%m-%d')}

JSON Output Format:
{{
  "action": "log_water" | "log_sleep" | "log_exercise" | "get_summary" | "start_meditation" | "none",
  "value_num": <number> | null,
  "value_str": "string" | null
}}

User Request Analysis:
1.  **Intent ("action"):**
    - "I drank 500ml of water", "log 1 cup water" -> "log_water"
    - "I slept for 8 hours", "log 7.5 hours sleep" -> "log_sleep"
    - "I went for a 30 minute run", "log 45 min gym" -> "log_exercise"
    - "what's my health summary", "how am i doing today" -> "get_summary"
    - "start a 10 minute meditation" -> "start_meditation"
2.  **Number ("value_num"):**
    - For water, convert to ml (e.g., "1 cup" = 250, "1 liter" = 1000, "500ml" = 500).
    - For sleep, convert to hours (e.g., "8 hours" = 8.0, "7.5 hours" = 7.5).
    - For exercise/meditation, convert to minutes.
3.  **String ("value_str"):**
    - For exercise, the type (e.g., "running", "gym", "yoga").

Examples:
User: "I drank a 500ml bottle of water"
JSON: {{ "action": "log_water", "value_num": 500, "value_str": null }}

User: "I drank a cup of water"
JSON: {{ "action": "log_water", "value_num": 250, "value_str": null }}

User: "log that I slept for 7 and a half hours"
JSON: {{ "action": "log_sleep", "value_num": 7.5, "value_str": null }}

User: "I went for a 30 minute run"
JSON: {{ "action": "log_exercise", "value_num": 30, "value_str": "running" }}

User: "I worked out at the gym for 45 minutes"
JSON: {{ "action": "log_exercise", "value_num": 45, "value_str": "gym" }}

User: "start a 5 minute meditation"
JSON: {{ "action": "start_meditation", "value_num": 5, "value_str": null }}

User: "how's my health summary looking?"
JSON: {{ "action": "get_summary", "value_num": null, "value_str": null }}

User: "what's the weather?"
JSON: {{ "action": "none", "value_num": null, "value_str": null }}
"""
        
        # We call the LLM to get the JSON command
        llm_response_json = ""
        try:
            full_response = ""
            # We pass a clean system prompt context
            llm_context = [{"role": "system", "content": system_prompt}]

            for chunk in self.llm.generate(prompt=query, context=llm_context):
                full_response += chunk
            
            match = re.search(r'\{.*\}', full_response, re.DOTALL)
            if not match:
                print(f"[Health Core] LLM did not return valid JSON: {full_response}")
                yield from self.llm.generate(query, context=[])  # Fallback to general chat
                return

            llm_response_json = match.group(0)
            # Make JSON robust against Python-likes from mocks/LLM
            llm_response_json = (
                llm_response_json
                .replace("None", "null")
                .replace("True", "true")
                .replace("False", "false")
            )
            command_data = json.loads(llm_response_json)
            action = command_data.get("action")
            value_num = command_data.get("value_num")
            value_str = command_data.get("value_str")

            print(f"[Health Core] LLM generated command: {command_data}")

            # Now, execute the command parsed by the LLM
            if action == "log_water":
                if value_num is None:
                    yield "How much water did you drink? Please specify the amount."
                    return
                yield self.productivity_ai.log_water(amount_ml=int(value_num))
            
            elif action == "log_sleep":
                if value_num is None:
                    yield "How many hours did you sleep? Please specify the duration."
                    return
                yield self.productivity_ai.log_sleep(hours=float(value_num))

            elif action == "log_exercise":
                if value_num is None or value_str is None:
                    yield "Please specify the type of exercise and duration."
                    return
                yield self.productivity_ai.log_exercise(exercise_type=str(value_str), duration_minutes=int(value_num))

            elif action == "get_summary":
                yield self.productivity_ai.get_health_summary()
            
            elif action == "start_meditation":
                if value_num is None:
                    value_num = 10  # Default to 10 minutes
                yield f"🧘 Starting a {value_num} minute meditation session. Take a deep breath and relax...\n\n(In a real implementation, a timer would run here)\n\n✨ Your meditation session is complete. Well done!"
            
            else:  # action == "none"
                print("[Health Core] LLM classified as 'none'. Passing to general chat.")
                yield from self.llm.generate(query, context=[])

        except json.JSONDecodeError:
            print(f"[Health Core] Error decoding LLM JSON: {llm_response_json}")
            yield "I had a problem parsing that health command. Please try again."
        except Exception as e:
            print(f"[Health Core] Error in _handle_llm_health: {e}")
            import traceback
            traceback.print_exc()
            yield "I'm sorry, I ran into an error trying to process that."