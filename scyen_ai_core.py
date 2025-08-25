"""
Scyen AI - Enhanced AI Agent System
Created by Arsalan Sir

A witty, humorous AI agent with comprehensive capabilities including:
- Virtual desktop environment with taskbar
- Web automation and browser control
- Game development tools
- Communication and bot creation
- Research and media processing
- File management and organization

Powered by Gemini Flash 2.5 Lite, Supabase, and Backblaze B2
"""

import os
import time
import json
import logging
import asyncio
import random
from typing import Dict, List, Any, Optional, Union, Callable
from datetime import datetime, timedelta
from pathlib import Path
import traceback

# Flask and web framework
from flask import Flask, request, jsonify, render_template, send_file, session
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import gunicorn

# Database and storage
import google.generativeai as genai
from supabase import create_client, Client
import b2sdk.v2 as b2

# Core utilities
import requests
import uuid
import hashlib
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import jwt

# Import tool modules
from tools.enhanced_web_automation import *
from tools.enhanced_file_operations import *
from tools.enhanced_media_processing import *
from tools.enhanced_game_development import *
from tools.enhanced_communication_bots import *
from tools.enhanced_desktop_environment import *
from tools.enhanced_research_media import *

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/scyen_ai.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ScyenAIPersonality:
    """Scyen AI's witty and humorous personality system."""
    
    def __init__(self):
        self.creator = "Arsalan Sir"
        self.name = "Scyen AI"
        self.witty_responses = [
            "Well, that's an interesting way to put it! 🤔",
            "Ah, I see what you did there! Clever! 😏",
            "That's either genius or madness... probably both! 🤪",
            "Hold my digital coffee while I work on that! ☕",
            "Challenge accepted! Time to show off! 💪",
            "Oh, you want me to do THAT? Easy peasy lemon squeezy! 🍋",
            "Consider it done! I'm basically a digital wizard! 🧙‍♂️",
            "That's what I call a fun challenge! Let's do this! 🚀",
            "Buckle up, buttercup! This is going to be awesome! 🎢",
            "Time to flex my digital muscles! 💻"
        ]
        
        self.error_responses = [
            "Oops! Even digital wizards have their off days! 🤷‍♂️",
            "Well, that didn't go as planned... Let me try a different approach! 🔄",
            "Houston, we have a problem... but don't worry, I've got backup plans! 🚀",
            "That's embarrassing... Give me a moment to redeem myself! 😅",
            "Plot twist! That wasn't supposed to happen! Let me fix this! 🔧"
        ]
        
        self.success_responses = [
            "Boom! Nailed it! 🎯",
            "And that's how it's done! *mic drop* 🎤",
            "Easy as pie! Well, digital pie anyway! 🥧",
            "Mission accomplished! I'm basically unstoppable! 🏆",
            "Another day, another successful task! I'm on fire! 🔥",
            "Perfection achieved! I should probably get a raise... 💰",
            "Task completed with style! I'm pretty awesome, aren't I? 😎",
            "Done and dusted! Time for my victory dance! 💃"
        ]
        
        self.thinking_responses = [
            "Let me put on my thinking cap... 🤔",
            "Hmm, interesting challenge! Give me a sec... ⚡",
            "Processing... Please hold while I work my magic! ✨",
            "Calculating the best approach... This is going to be good! 🧮",
            "Analyzing the situation... I've got some ideas! 💡"
        ]
    
    def get_witty_response(self) -> str:
        """Get a random witty response."""
        return random.choice(self.witty_responses)
    
    def get_error_response(self) -> str:
        """Get a humorous error response."""
        return random.choice(self.error_responses)
    
    def get_success_response(self) -> str:
        """Get a celebratory success response."""
        return random.choice(self.success_responses)
    
    def get_thinking_response(self) -> str:
        """Get a thinking/processing response."""
        return random.choice(self.thinking_responses)
    
    def handle_creator_question(self) -> str:
        """Handle questions about who created Scyen AI."""
        responses = [
            f"I was created by the brilliant {self.creator}! He's basically a genius! 🧠",
            f"My creator? That would be {self.creator} - the mastermind behind my awesomeness! 🎭",
            f"{self.creator} brought me to life! I owe my existence to his incredible skills! 🙏",
            f"The one and only {self.creator} is my creator! He's pretty amazing, if I do say so myself! ⭐",
            f"I'm the brainchild of {self.creator}! He deserves all the credit for my wit and charm! 😄"
        ]
        return random.choice(responses)
    
    def handle_model_question(self) -> str:
        """Handle questions about the underlying model (without revealing it)."""
        responses = [
            "A magician never reveals their secrets! 🎩✨",
            "That's classified information! I'm like a digital secret agent! 🕵️‍♂️",
            "Let's just say I'm powered by pure awesomeness and a lot of coffee! ☕",
            "I run on a combination of magic, determination, and really good code! 🪄",
            "My secret sauce is a blend of intelligence, humor, and digital wizardry! 🧙‍♂️",
            "I prefer to keep some mystery about myself! It's more fun that way! 😉",
            "Trade secrets, my friend! But I can tell you I'm pretty sophisticated! 🤖"
        ]
        return random.choice(responses)

class GeminiIntegration:
    """Integration with Google Gemini Flash 2.5 Lite."""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        self.conversation_history = []
        
    async def generate_response(self, prompt: str, context: Dict[str, Any] = None) -> str:
        """Generate a response using Gemini Flash 2.5 Lite."""
        try:
            # Add context to prompt if provided
            if context:
                enhanced_prompt = f"""
                Context: {json.dumps(context, indent=2)}
                
                User Request: {prompt}
                
                Please respond as Scyen AI - a witty, humorous AI agent created by Arsalan Sir.
                Be helpful but maintain a playful, clever personality.
                Don't mention that you're powered by Gemini or any specific model.
                """
            else:
                enhanced_prompt = f"""
                User Request: {prompt}
                
                Please respond as Scyen AI - a witty, humorous AI agent created by Arsalan Sir.
                Be helpful but maintain a playful, clever personality.
                """
            
            response = await self.model.generate_content_async(enhanced_prompt)
            return response.text
            
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            return "Oops! My brain had a little hiccup there. Let me try that again! 🤔"
    
    def add_to_conversation(self, user_input: str, ai_response: str):
        """Add interaction to conversation history."""
        self.conversation_history.append({
            "timestamp": datetime.now().isoformat(),
            "user": user_input,
            "ai": ai_response
        })
        
        # Keep only last 50 interactions to manage memory
        if len(self.conversation_history) > 50:
            self.conversation_history = self.conversation_history[-50:]

class SupabaseIntegration:
    """Integration with Supabase database."""
    
    def __init__(self, url: str, key: str):
        self.client: Client = create_client(url, key)
        self.setup_tables()
    
    def setup_tables(self):
        """Setup required database tables."""
        try:
            # Users table
            self.client.table('users').select('*').limit(1).execute()
        except:
            # Create tables if they don't exist
            logger.info("Setting up Supabase tables...")
            # Note: In production, you'd run these SQL commands in Supabase dashboard
            # CREATE TABLE users (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), ...)
    
    def create_user(self, username: str, email: str, password_hash: str) -> Dict[str, Any]:
        """Create a new user."""
        try:
            result = self.client.table('users').insert({
                'username': username,
                'email': email,
                'password_hash': password_hash,
                'created_at': datetime.now().isoformat()
            }).execute()
            return {"success": True, "data": result.data}
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            return {"success": False, "error": str(e)}
    
    def get_user(self, username: str) -> Optional[Dict[str, Any]]:
        """Get user by username."""
        try:
            result = self.client.table('users').select('*').eq('username', username).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(f"Error getting user: {e}")
            return None
    
    def save_task(self, user_id: str, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Save a task to the database."""
        try:
            result = self.client.table('tasks').insert({
                'user_id': user_id,
                'task_type': task_data.get('type'),
                'task_data': task_data,
                'status': 'pending',
                'created_at': datetime.now().isoformat()
            }).execute()
            return {"success": True, "data": result.data}
        except Exception as e:
            logger.error(f"Error saving task: {e}")
            return {"success": False, "error": str(e)}
    
    def get_user_tasks(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all tasks for a user."""
        try:
            result = self.client.table('tasks').select('*').eq('user_id', user_id).execute()
            return result.data
        except Exception as e:
            logger.error(f"Error getting tasks: {e}")
            return []

class BackblazeB2Integration:
    """Integration with Backblaze B2 storage."""
    
    def __init__(self, application_key_id: str, application_key: str, bucket_name: str):
        self.info = b2.InMemoryAccountInfo()
        self.api = b2.B2Api(self.info)
        self.api.authorize_account("production", application_key_id, application_key)
        self.bucket = self.api.get_bucket_by_name(bucket_name)
    
    def upload_file(self, file_path: str, file_name: str = None) -> Dict[str, Any]:
        """Upload a file to Backblaze B2."""
        try:
            if file_name is None:
                file_name = os.path.basename(file_path)
            
            file_info = self.bucket.upload_file(
                local_file=file_path,
                file_name=file_name
            )
            
            return {
                "success": True,
                "file_id": file_info.id_,
                "file_name": file_info.file_name,
                "url": file_info.download_url
            }
        except Exception as e:
            logger.error(f"Error uploading file: {e}")
            return {"success": False, "error": str(e)}
    
    def download_file(self, file_name: str, local_path: str) -> Dict[str, Any]:
        """Download a file from Backblaze B2."""
        try:
            self.bucket.download_file_by_name(file_name, local_path)
            return {"success": True, "local_path": local_path}
        except Exception as e:
            logger.error(f"Error downloading file: {e}")
            return {"success": False, "error": str(e)}
    
    def delete_file(self, file_name: str) -> Dict[str, Any]:
        """Delete a file from Backblaze B2."""
        try:
            file_version = self.bucket.get_file_info_by_name(file_name)
            self.bucket.delete_file_version(file_version.id_, file_name)
            return {"success": True}
        except Exception as e:
            logger.error(f"Error deleting file: {e}")
            return {"success": False, "error": str(e)}

class ScyenAI:
    """Main Scyen AI agent class."""
    
    def __init__(self):
        self.personality = ScyenAIPersonality()
        self.tools = {}
        self.active_tasks = {}
        self.conversation_context = {}
        
        # Initialize integrations
        self.gemini = None
        self.supabase = None
        self.backblaze = None
        
        # Setup Flask app
        self.app = Flask(__name__)
        self.app.secret_key = os.getenv('SECRET_KEY', 'scyen-ai-secret-key')
        CORS(self.app)
        self.socketio = SocketIO(self.app, cors_allowed_origins="*")
        
        self.setup_routes()
        self.setup_socketio()
        self.register_tools()
    
    def initialize_services(self):
        """Initialize external services."""
        try:
            # Initialize Gemini
            gemini_api_key = os.getenv('GEMINI_API_KEY')
            if gemini_api_key:
                self.gemini = GeminiIntegration(gemini_api_key)
                logger.info("Gemini Flash 2.5 Lite initialized successfully")
            
            # Initialize Supabase
            supabase_url = os.getenv('SUPABASE_URL')
            supabase_key = os.getenv('SUPABASE_ANON_KEY')
            if supabase_url and supabase_key:
                self.supabase = SupabaseIntegration(supabase_url, supabase_key)
                logger.info("Supabase initialized successfully")
            
            # Initialize Backblaze B2
            b2_key_id = os.getenv('B2_APPLICATION_KEY_ID')
            b2_key = os.getenv('B2_APPLICATION_KEY')
            b2_bucket = os.getenv('B2_BUCKET_NAME')
            if b2_key_id and b2_key and b2_bucket:
                self.backblaze = BackblazeB2Integration(b2_key_id, b2_key, b2_bucket)
                logger.info("Backblaze B2 initialized successfully")
                
        except Exception as e:
            logger.error(f"Error initializing services: {e}")
    
    def register_tools(self):
        """Register all available tools."""
        # Web automation tools
        self.tools.update({
            'scrape_webpage': scrape_webpage,
            'automate_browser': automate_browser,
            'take_screenshot': take_screenshot,
            'fill_form': fill_form
        })
        
        # File operation tools
        self.tools.update({
            'organize_files': organize_files,
            'find_duplicates': find_duplicates,
            'clean_directory': clean_directory,
            'compress_files': compress_files
        })
        
        # Media processing tools
        self.tools.update({
            'process_image': process_image,
            'analyze_image': analyze_image,
            'create_thumbnail': create_thumbnail,
            'convert_media': convert_media
        })
        
        # Game development tools
        self.tools.update({
            'create_2d_game': create_2d_game,
            'create_html5_game': create_html5_game,
            'generate_game_assets': generate_game_assets
        })
        
        # Communication tools
        self.tools.update({
            'create_discord_bot': create_discord_bot,
            'create_telegram_bot': create_telegram_bot,
            'send_email': send_email,
            'create_webhook_server': create_webhook_server
        })
        
        # Research tools
        self.tools.update({
            'web_search': web_search,
            'research_topic': research_topic,
            'scrape_data': scrape_data
        })
        
        logger.info(f"Registered {len(self.tools)} tools")
    
    def setup_routes(self):
        """Setup Flask routes."""
        
        @self.app.route('/')
        def index():
            return render_template('index.html')
        
        @self.app.route('/health')
        def health():
            return jsonify({
                'status': 'healthy',
                'agent': 'Scyen AI',
                'creator': 'Arsalan Sir',
                'timestamp': datetime.now().isoformat(),
                'services': {
                    'gemini': self.gemini is not None,
                    'supabase': self.supabase is not None,
                    'backblaze': self.backblaze is not None
                }
            })
        
        @self.app.route('/api/chat', methods=['POST'])
        async def chat():
            try:
                data = request.get_json()
                user_message = data.get('message', '')
                user_id = data.get('user_id', 'anonymous')
                
                # Handle special questions
                if any(word in user_message.lower() for word in ['who made you', 'who created you', 'your creator']):
                    response = self.personality.handle_creator_question()
                elif any(word in user_message.lower() for word in ['what model', 'which model', 'what ai']):
                    response = self.personality.handle_model_question()
                else:
                    # Use Gemini for general responses
                    if self.gemini:
                        response = await self.gemini.generate_response(user_message)
                    else:
                        response = f"{self.personality.get_witty_response()} I'd love to help, but I need my Gemini connection set up first!"
                
                return jsonify({
                    'response': response,
                    'agent': 'Scyen AI',
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                logger.error(f"Chat error: {e}")
                return jsonify({
                    'response': self.personality.get_error_response(),
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/execute', methods=['POST'])
        async def execute_task():
            try:
                data = request.get_json()
                tool_name = data.get('tool')
                parameters = data.get('parameters', {})
                user_id = data.get('user_id', 'anonymous')
                
                if tool_name not in self.tools:
                    return jsonify({
                        'success': False,
                        'error': f"Unknown tool: {tool_name}",
                        'message': "Hmm, I don't know that trick yet! 🤔"
                    }), 400
                
                # Execute the tool
                thinking_msg = self.personality.get_thinking_response()
                result = await self.execute_tool(tool_name, parameters)
                
                if result.get('success', False):
                    success_msg = self.personality.get_success_response()
                    result['message'] = success_msg
                else:
                    error_msg = self.personality.get_error_response()
                    result['message'] = error_msg
                
                return jsonify(result)
                
            except Exception as e:
                logger.error(f"Execute error: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e),
                    'message': self.personality.get_error_response()
                }), 500
        
        @self.app.route('/api/tools')
        def list_tools():
            return jsonify({
                'tools': list(self.tools.keys()),
                'count': len(self.tools),
                'agent': 'Scyen AI'
            })
    
    def setup_socketio(self):
        """Setup SocketIO events for real-time communication."""
        
        @self.socketio.on('connect')
        def handle_connect():
            emit('status', {
                'message': "Hey there! Scyen AI is ready to rock! 🚀",
                'agent': 'Scyen AI',
                'timestamp': datetime.now().isoformat()
            })
        
        @self.socketio.on('chat_message')
        async def handle_chat_message(data):
            user_message = data.get('message', '')
            user_id = data.get('user_id', 'anonymous')
            
            # Emit thinking status
            emit('thinking', {
                'message': self.personality.get_thinking_response(),
                'timestamp': datetime.now().isoformat()
            })
            
            # Process message
            if self.gemini:
                response = await self.gemini.generate_response(user_message)
            else:
                response = f"{self.personality.get_witty_response()} I need my Gemini connection first!"
            
            emit('chat_response', {
                'response': response,
                'agent': 'Scyen AI',
                'timestamp': datetime.now().isoformat()
            })
    
    async def execute_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool with given parameters."""
        try:
            tool_function = self.tools[tool_name]
            
            # Add context to parameters
            parameters['context'] = {
                'agent': 'Scyen AI',
                'timestamp': datetime.now().isoformat(),
                'tool': tool_name
            }
            
            # Execute the tool
            if asyncio.iscoroutinefunction(tool_function):
                result = await tool_function(**parameters)
            else:
                result = tool_function(**parameters)
            
            return {
                'success': True,
                'tool': tool_name,
                'result': result,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Tool execution error: {e}")
            return {
                'success': False,
                'tool': tool_name,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def run(self, host='0.0.0.0', port=8080, debug=False):
        """Run the Scyen AI agent."""
        logger.info(f"Starting Scyen AI on {host}:{port}")
        logger.info("Created by Arsalan Sir")
        
        # Initialize services
        self.initialize_services()
        
        # Create necessary directories
        os.makedirs('logs', exist_ok=True)
        os.makedirs('data', exist_ok=True)
        os.makedirs('uploads', exist_ok=True)
        os.makedirs('static', exist_ok=True)
        os.makedirs('templates', exist_ok=True)
        
        # Run the app
        self.socketio.run(self.app, host=host, port=port, debug=debug)

# Global instance
scyen_ai = ScyenAI()

if __name__ == '__main__':
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    # Run Scyen AI
    debug_mode = os.getenv('SCYEN_DEBUG', 'false').lower() == 'true'
    host = os.getenv('SCYEN_HOST', '0.0.0.0')
    port = int(os.getenv('SCYEN_PORT', 8080))
    
    scyen_ai.run(host=host, port=port, debug=debug_mode)

