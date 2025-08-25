"""
Enhanced AI Agent Core Framework
Implements the central agent loop and tool orchestration system with advanced capabilities.
"""

import json
import logging
import time
import uuid
import re
import asyncio
import threading
from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, asdict, field
from enum import Enum
from queue import Queue, Empty
from pathlib import Path
import importlib
import inspect

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"

class ToolCategory(Enum):
    WEB_AUTOMATION = "web_automation"
    FILE_OPERATIONS = "file_operations"
    MEDIA_PROCESSING = "media_processing"
    DEVELOPMENT = "development"
    COMMUNICATION = "communication"
    RESEARCH = "research"
    UTILITY = "utility"
    GAME_DEVELOPMENT = "game_development"
    BOT_CREATION = "bot_creation"
    E_COMMERCE = "e_commerce"

@dataclass
class ToolMetadata:
    """Enhanced metadata describing a tool's capabilities and requirements."""
    name: str
    description: str
    category: ToolCategory
    input_schema: Dict[str, Any]
    output_schema: Dict[str, Any]
    required_params: List[str]
    optional_params: List[str]
    dependencies: List[str] = field(default_factory=list)
    version: str = "1.0.0"
    author: str = "Enhanced AI Agent"
    tags: List[str] = field(default_factory=list)
    examples: List[Dict[str, Any]] = field(default_factory=list)
    performance_metrics: Dict[str, Any] = field(default_factory=dict)
    security_level: str = "safe"  # safe, moderate, high_risk
    resource_requirements: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ToolResult:
    """Enhanced result returned by tool execution."""
    success: bool
    data: Any = None
    error: str = None
    execution_time: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    warnings: List[str] = field(default_factory=list)
    performance_metrics: Dict[str, Any] = field(default_factory=dict)
    resource_usage: Dict[str, Any] = field(default_factory=dict)

@dataclass
class AgentTask:
    """Enhanced task representation with comprehensive tracking."""
    id: str
    user_input: str
    context: Dict[str, Any]
    status: TaskStatus = TaskStatus.PENDING
    created_at: float = field(default_factory=time.time)
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    paused_at: Optional[float] = None
    result: Any = None
    error: str = None
    steps: List[Dict[str, Any]] = field(default_factory=list)
    priority: int = 5  # 1-10, higher is more important
    estimated_duration: Optional[float] = None
    actual_duration: Optional[float] = None
    retry_count: int = 0
    max_retries: int = 3
    tags: List[str] = field(default_factory=list)
    parent_task_id: Optional[str] = None
    subtask_ids: List[str] = field(default_factory=list)

class EnhancedToolRegistry:
    """Enhanced registry for managing available tools and their metadata."""
    
    def __init__(self):
        self.tools: Dict[str, Callable] = {}
        self.metadata: Dict[str, ToolMetadata] = {}
        self.categories: Dict[ToolCategory, List[str]] = {}
        self.performance_history: Dict[str, List[Dict[str, Any]]] = {}
        self.usage_statistics: Dict[str, Dict[str, Any]] = {}
        self.tool_dependencies: Dict[str, List[str]] = {}
        
    def register_tool(self, metadata: ToolMetadata, tool_func: Callable):
        """Register a new tool with enhanced validation and tracking."""
        # Validate tool function signature
        sig = inspect.signature(tool_func)
        required_params = set(metadata.required_params)
        optional_params = set(metadata.optional_params)
        func_params = set(sig.parameters.keys())
        
        if not required_params.issubset(func_params):
            missing = required_params - func_params
            raise ValueError(f"Tool function missing required parameters: {missing}")
        
        # Register tool
        self.tools[metadata.name] = tool_func
        self.metadata[metadata.name] = metadata
        
        # Update category index
        if metadata.category not in self.categories:
            self.categories[metadata.category] = []
        self.categories[metadata.category].append(metadata.name)
        
        # Initialize performance tracking
        self.performance_history[metadata.name] = []
        self.usage_statistics[metadata.name] = {
            'total_calls': 0,
            'successful_calls': 0,
            'failed_calls': 0,
            'average_execution_time': 0.0,
            'last_used': None
        }
        
        # Track dependencies
        self.tool_dependencies[metadata.name] = metadata.dependencies.copy()
        
        logger.info(f"Registered enhanced tool: {metadata.name} in category: {metadata.category.value}")
    
    def get_tool(self, name: str) -> Optional[Callable]:
        """Get a tool by name."""
        return self.tools.get(name)
    
    def get_metadata(self, name: str) -> Optional[ToolMetadata]:
        """Get tool metadata by name."""
        return self.metadata.get(name)
    
    def list_tools(self, category: Optional[ToolCategory] = None, tags: Optional[List[str]] = None) -> List[str]:
        """List available tools with enhanced filtering."""
        if category:
            tools = self.categories.get(category, [])
        else:
            tools = list(self.tools.keys())
        
        if tags:
            filtered_tools = []
            for tool_name in tools:
                metadata = self.metadata.get(tool_name)
                if metadata and any(tag in metadata.tags for tag in tags):
                    filtered_tools.append(tool_name)
            tools = filtered_tools
        
        return tools
    
    def search_tools(self, query: str, category: Optional[ToolCategory] = None) -> List[str]:
        """Enhanced tool search with relevance scoring."""
        query_lower = query.lower()
        matches = []
        
        tools_to_search = self.list_tools(category) if category else list(self.tools.keys())
        
        for name in tools_to_search:
            metadata = self.metadata[name]
            score = 0
            
            # Name match (highest priority)
            if query_lower in name.lower():
                score += 10
            
            # Description match
            if query_lower in metadata.description.lower():
                score += 5
            
            # Tag match
            for tag in metadata.tags:
                if query_lower in tag.lower():
                    score += 3
            
            if score > 0:
                matches.append((name, score))
        
        # Sort by relevance score
        matches.sort(key=lambda x: x[1], reverse=True)
        return [name for name, score in matches]
    
    def get_tool_recommendations(self, context: Dict[str, Any]) -> List[str]:
        """Get tool recommendations based on context and usage patterns."""
        recommendations = []
        
        # Analyze context for relevant tools
        user_input = context.get('user_input', '').lower()
        
        # Simple keyword-based recommendations
        keyword_mappings = {
            'website': [ToolCategory.DEVELOPMENT, ToolCategory.WEB_AUTOMATION],
            'game': [ToolCategory.GAME_DEVELOPMENT, ToolCategory.DEVELOPMENT],
            'image': [ToolCategory.MEDIA_PROCESSING],
            'video': [ToolCategory.MEDIA_PROCESSING],
            'email': [ToolCategory.COMMUNICATION],
            'bot': [ToolCategory.BOT_CREATION, ToolCategory.COMMUNICATION],
            'research': [ToolCategory.RESEARCH, ToolCategory.WEB_AUTOMATION],
            'file': [ToolCategory.FILE_OPERATIONS],
            'download': [ToolCategory.WEB_AUTOMATION, ToolCategory.MEDIA_PROCESSING]
        }
        
        relevant_categories = set()
        for keyword, categories in keyword_mappings.items():
            if keyword in user_input:
                relevant_categories.update(categories)
        
        # Get tools from relevant categories
        for category in relevant_categories:
            tools = self.list_tools(category)
            recommendations.extend(tools[:3])  # Top 3 from each category
        
        return list(set(recommendations))  # Remove duplicates
    
    def update_performance_metrics(self, tool_name: str, result: ToolResult):
        """Update performance metrics for a tool."""
        if tool_name not in self.performance_history:
            return
        
        # Update performance history
        self.performance_history[tool_name].append({
            'timestamp': time.time(),
            'success': result.success,
            'execution_time': result.execution_time,
            'resource_usage': result.resource_usage
        })
        
        # Keep only last 100 entries
        if len(self.performance_history[tool_name]) > 100:
            self.performance_history[tool_name] = self.performance_history[tool_name][-100:]
        
        # Update usage statistics
        stats = self.usage_statistics[tool_name]
        stats['total_calls'] += 1
        stats['last_used'] = time.time()
        
        if result.success:
            stats['successful_calls'] += 1
        else:
            stats['failed_calls'] += 1
        
        # Update average execution time
        total_time = stats['average_execution_time'] * (stats['total_calls'] - 1) + result.execution_time
        stats['average_execution_time'] = total_time / stats['total_calls']

class EnhancedContextManager:
    """Enhanced context management with sophisticated state tracking."""
    
    def __init__(self):
        self.conversation_history: List[Dict[str, Any]] = []
        self.task_context: Dict[str, Any] = {}
        self.shared_data: Dict[str, Any] = {}
        self.user_preferences: Dict[str, Any] = {}
        self.session_data: Dict[str, Any] = {}
        self.workflow_state: Dict[str, Any] = {}
        self.context_embeddings: Dict[str, Any] = {}
        
    def add_message(self, role: str, content: str, metadata: Optional[Dict[str, Any]] = None):
        """Add a message to conversation history with enhanced metadata."""
        message = {
            "role": role,
            "content": content,
            "timestamp": time.time(),
            "metadata": metadata or {},
            "id": str(uuid.uuid4()),
            "tokens": len(content.split()),  # Simple token count
            "language": self._detect_language(content),
            "sentiment": self._analyze_sentiment(content),
            "entities": self._extract_entities(content)
        }
        self.conversation_history.append(message)
        
        # Maintain conversation history size
        if len(self.conversation_history) > 1000:
            self.conversation_history = self.conversation_history[-1000:]
    
    def get_recent_messages(self, count: int = 10, role: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get recent conversation messages with optional role filtering."""
        messages = self.conversation_history
        
        if role:
            messages = [msg for msg in messages if msg['role'] == role]
        
        return messages[-count:]
    
    def get_context_summary(self) -> Dict[str, Any]:
        """Generate a comprehensive context summary."""
        recent_messages = self.get_recent_messages(20)
        
        return {
            'total_messages': len(self.conversation_history),
            'recent_activity': len(recent_messages),
            'active_tasks': len([k for k, v in self.task_context.items() if isinstance(v, dict) and v.get('status') == 'active']),
            'shared_data_keys': list(self.shared_data.keys()),
            'user_preferences': self.user_preferences,
            'session_duration': time.time() - self.session_data.get('start_time', time.time()),
            'dominant_language': self._get_dominant_language(),
            'conversation_topics': self._extract_topics(recent_messages)
        }
    
    def set_context(self, key: str, value: Any, scope: str = 'task'):
        """Set context value with scope management."""
        if scope == 'task':
            self.task_context[key] = value
        elif scope == 'session':
            self.session_data[key] = value
        elif scope == 'user':
            self.user_preferences[key] = value
        elif scope == 'workflow':
            self.workflow_state[key] = value
    
    def get_context(self, key: str, default: Any = None, scope: str = 'task') -> Any:
        """Get context value with scope management."""
        if scope == 'task':
            return self.task_context.get(key, default)
        elif scope == 'session':
            return self.session_data.get(key, default)
        elif scope == 'user':
            return self.user_preferences.get(key, default)
        elif scope == 'workflow':
            return self.workflow_state.get(key, default)
        return default
    
    def share_data(self, key: str, value: Any, ttl: Optional[float] = None):
        """Share data between tools with optional TTL."""
        self.shared_data[key] = {
            'value': value,
            'timestamp': time.time(),
            'ttl': ttl
        }
    
    def get_shared_data(self, key: str, default: Any = None) -> Any:
        """Get shared data with TTL checking."""
        if key not in self.shared_data:
            return default
        
        data = self.shared_data[key]
        
        # Check TTL
        if data.get('ttl') and time.time() - data['timestamp'] > data['ttl']:
            del self.shared_data[key]
            return default
        
        return data['value']
    
    def clear_context(self, scope: Optional[str] = None):
        """Clear context with optional scope specification."""
        if scope == 'task' or scope is None:
            self.task_context.clear()
        if scope == 'shared' or scope is None:
            self.shared_data.clear()
        if scope == 'workflow' or scope is None:
            self.workflow_state.clear()
        if scope == 'session':
            self.session_data.clear()
        if scope == 'all':
            self.task_context.clear()
            self.shared_data.clear()
            self.workflow_state.clear()
            self.session_data.clear()
            self.conversation_history.clear()
    
    def _detect_language(self, text: str) -> str:
        """Simple language detection (placeholder)."""
        # In a real implementation, use a proper language detection library
        return 'en'
    
    def _analyze_sentiment(self, text: str) -> str:
        """Simple sentiment analysis (placeholder)."""
        # In a real implementation, use a proper sentiment analysis library
        positive_words = ['good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic']
        negative_words = ['bad', 'terrible', 'awful', 'horrible', 'disappointing']
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'
    
    def _extract_entities(self, text: str) -> List[str]:
        """Simple entity extraction (placeholder)."""
        # In a real implementation, use NLP libraries like spaCy
        entities = []
        
        # Simple URL detection
        url_pattern = r'https?://[^\s]+'
        urls = re.findall(url_pattern, text)
        entities.extend([f"URL:{url}" for url in urls])
        
        # Simple email detection
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        entities.extend([f"EMAIL:{email}" for email in emails])
        
        return entities
    
    def _get_dominant_language(self) -> str:
        """Get the dominant language from conversation history."""
        # Simple implementation - in reality, analyze all messages
        return 'en'
    
    def _extract_topics(self, messages: List[Dict[str, Any]]) -> List[str]:
        """Extract topics from recent messages (placeholder)."""
        # In a real implementation, use topic modeling
        topics = []
        
        # Simple keyword-based topic extraction
        topic_keywords = {
            'development': ['code', 'program', 'website', 'app', 'development', 'build'],
            'media': ['image', 'video', 'audio', 'photo', 'music', 'media'],
            'automation': ['automate', 'bot', 'script', 'automatic', 'schedule'],
            'research': ['research', 'analyze', 'study', 'investigate', 'find']
        }
        
        all_text = ' '.join([msg['content'].lower() for msg in messages])
        
        for topic, keywords in topic_keywords.items():
            if any(keyword in all_text for keyword in keywords):
                topics.append(topic)
        
        return topics

class EnhancedAgentCore:
    """Enhanced core agent implementation with advanced orchestration."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.tool_registry = EnhancedToolRegistry()
        self.context_manager = EnhancedContextManager()
        self.task_queue = Queue()
        self.active_tasks: Dict[str, AgentTask] = {}
        self.completed_tasks: Dict[str, AgentTask] = {}
        self.is_running = False
        self.worker_threads: List[threading.Thread] = []
        self.max_workers = self.config.get('max_workers', 3)
        self.task_timeout = self.config.get('task_timeout', 300)  # 5 minutes
        
        # Performance tracking
        self.performance_metrics = {
            'total_tasks': 0,
            'successful_tasks': 0,
            'failed_tasks': 0,
            'average_task_time': 0.0,
            'uptime_start': time.time()
        }
        
        # Initialize session
        self.context_manager.set_context('start_time', time.time(), 'session')
        self.context_manager.set_context('agent_id', str(uuid.uuid4()), 'session')
        
        # Initialize built-in tools
        self._register_builtin_tools()
    
    def _register_builtin_tools(self):
        """Register enhanced built-in tools."""
        # Enhanced echo tool
        echo_metadata = ToolMetadata(
            name="echo",
            description="Echo back the input text with optional formatting",
            category=ToolCategory.UTILITY,
            input_schema={"text": "string", "format": "string"},
            output_schema={"result": "string", "formatted": "boolean"},
            required_params=["text"],
            optional_params=["format"],
            tags=["test", "utility", "debug"],
            examples=[
                {"input": {"text": "Hello World"}, "output": {"result": "Echo: Hello World"}},
                {"input": {"text": "Test", "format": "upper"}, "output": {"result": "Echo: TEST"}}
            ]
        )
        self.tool_registry.register_tool(echo_metadata, self._enhanced_echo_tool)
        
        # Enhanced context tool
        context_metadata = ToolMetadata(
            name="context",
            description="Advanced context management with scope support",
            category=ToolCategory.UTILITY,
            input_schema={"action": "string", "key": "string", "value": "any", "scope": "string"},
            output_schema={"result": "any", "scope": "string"},
            required_params=["action"],
            optional_params=["key", "value", "scope"],
            tags=["context", "state", "management"],
            examples=[
                {"input": {"action": "get", "key": "user_name"}, "output": {"result": "John Doe"}},
                {"input": {"action": "set", "key": "theme", "value": "dark", "scope": "user"}, "output": {"result": "Set theme = dark in user scope"}}
            ]
        )
        self.tool_registry.register_tool(context_metadata, self._enhanced_context_tool)
        
        # Task management tool
        task_metadata = ToolMetadata(
            name="task_manager",
            description="Manage tasks, view status, and control execution",
            category=ToolCategory.UTILITY,
            input_schema={"action": "string", "task_id": "string", "filters": "object"},
            output_schema={"result": "any", "tasks": "array"},
            required_params=["action"],
            optional_params=["task_id", "filters"],
            tags=["task", "management", "status"],
            examples=[
                {"input": {"action": "list"}, "output": {"tasks": []}},
                {"input": {"action": "status", "task_id": "123"}, "output": {"result": {"status": "completed"}}}
            ]
        )
        self.tool_registry.register_tool(task_metadata, self._task_manager_tool)
        
        # Try to register external tool modules
        self._register_external_tools()
    
    def _enhanced_echo_tool(self, text: str, format: str = None) -> ToolResult:
        """Enhanced echo tool with formatting options."""
        try:
            result_text = text
            
            if format:
                if format.lower() == 'upper':
                    result_text = text.upper()
                elif format.lower() == 'lower':
                    result_text = text.lower()
                elif format.lower() == 'title':
                    result_text = text.title()
                elif format.lower() == 'reverse':
                    result_text = text[::-1]
            
            return ToolResult(
                success=True,
                data={
                    "result": f"Echo: {result_text}",
                    "original": text,
                    "formatted": format is not None,
                    "format_applied": format
                },
                metadata={"tool": "echo", "version": "2.0"}
            )
        except Exception as e:
            return ToolResult(success=False, error=str(e))
    
    def _enhanced_context_tool(self, action: str, key: str = None, value: Any = None, scope: str = 'task') -> ToolResult:
        """Enhanced context management tool."""
        try:
            if action == "get":
                if key:
                    result = self.context_manager.get_context(key, scope=scope)
                    return ToolResult(success=True, data={"result": result, "key": key, "scope": scope})
                else:
                    if scope == 'summary':
                        result = self.context_manager.get_context_summary()
                    else:
                        result = getattr(self.context_manager, f"{scope}_context", {})
                    return ToolResult(success=True, data={"result": result, "scope": scope})
            
            elif action == "set":
                if key and value is not None:
                    self.context_manager.set_context(key, value, scope)
                    return ToolResult(success=True, data={"result": f"Set {key} = {value} in {scope} scope", "key": key, "value": value, "scope": scope})
                else:
                    return ToolResult(success=False, error="Key and value required for set action")
            
            elif action == "clear":
                self.context_manager.clear_context(scope)
                return ToolResult(success=True, data={"result": f"Cleared {scope} context", "scope": scope})
            
            elif action == "share":
                if key and value is not None:
                    ttl = None
                    if isinstance(value, dict) and 'ttl' in value:
                        ttl = value.pop('ttl')
                    self.context_manager.share_data(key, value, ttl)
                    return ToolResult(success=True, data={"result": f"Shared data: {key}", "key": key, "ttl": ttl})
                else:
                    return ToolResult(success=False, error="Key and value required for share action")
            
            else:
                return ToolResult(success=False, error=f"Unknown action: {action}")
        
        except Exception as e:
            return ToolResult(success=False, error=str(e))
    
    def _task_manager_tool(self, action: str, task_id: str = None, filters: Dict[str, Any] = None) -> ToolResult:
        """Task management tool."""
        try:
            if action == "list":
                tasks = []
                task_dict = self.active_tasks if not filters or filters.get('status') != 'completed' else self.completed_tasks
                
                for tid, task in task_dict.items():
                    task_info = {
                        'id': task.id,
                        'status': task.status.value,
                        'created_at': task.created_at,
                        'user_input': task.user_input[:100] + '...' if len(task.user_input) > 100 else task.user_input,
                        'priority': task.priority,
                        'retry_count': task.retry_count
                    }
                    
                    if filters:
                        if filters.get('status') and task.status.value != filters['status']:
                            continue
                        if filters.get('priority') and task.priority < filters['priority']:
                            continue
                    
                    tasks.append(task_info)
                
                return ToolResult(success=True, data={"tasks": tasks, "total": len(tasks)})
            
            elif action == "status":
                if not task_id:
                    return ToolResult(success=False, error="Task ID required for status action")
                
                task = self.active_tasks.get(task_id) or self.completed_tasks.get(task_id)
                if not task:
                    return ToolResult(success=False, error=f"Task not found: {task_id}")
                
                return ToolResult(success=True, data={"result": asdict(task)})
            
            elif action == "cancel":
                if not task_id:
                    return ToolResult(success=False, error="Task ID required for cancel action")
                
                task = self.active_tasks.get(task_id)
                if not task:
                    return ToolResult(success=False, error=f"Active task not found: {task_id}")
                
                task.status = TaskStatus.CANCELLED
                return ToolResult(success=True, data={"result": f"Task {task_id} cancelled"})
            
            elif action == "retry":
                if not task_id:
                    return ToolResult(success=False, error="Task ID required for retry action")
                
                task = self.completed_tasks.get(task_id)
                if not task or task.status != TaskStatus.FAILED:
                    return ToolResult(success=False, error=f"Failed task not found: {task_id}")
                
                # Reset task for retry
                task.status = TaskStatus.PENDING
                task.retry_count += 1
                task.error = None
                task.started_at = None
                task.completed_at = None
                
                # Move back to active tasks
                self.active_tasks[task_id] = task
                del self.completed_tasks[task_id]
                self.task_queue.put(task)
                
                return ToolResult(success=True, data={"result": f"Task {task_id} queued for retry"})
            
            else:
                return ToolResult(success=False, error=f"Unknown action: {action}")
        
        except Exception as e:
            return ToolResult(success=False, error=str(e))
    
    def _register_external_tools(self):
        """Register external tool modules."""
        tool_modules = [
            'enhanced_web_automation',
            'enhanced_file_operations', 
            'enhanced_media_processing',
            'enhanced_development_tools',
            'enhanced_communication_tools',
            'enhanced_research_tools'
        ]
        
        for module_name in tool_modules:
            try:
                # Try to import and register tools from module
                module = importlib.import_module(f'tools.{module_name}')
                if hasattr(module, 'ENHANCED_TOOLS'):
                    for tool_config in module.ENHANCED_TOOLS:
                        self.tool_registry.register_tool(
                            tool_config['metadata'],
                            tool_config['function']
                        )
                logger.info(f"Successfully registered tools from {module_name}")
            except ImportError as e:
                logger.warning(f"Could not import {module_name}: {e}")
            except Exception as e:
                logger.error(f"Error registering tools from {module_name}: {e}")
    
    def start(self):
        """Start the enhanced agent with multiple worker threads."""
        if self.is_running:
            return
        
        self.is_running = True
        
        # Start worker threads
        for i in range(self.max_workers):
            worker = threading.Thread(target=self._worker_loop, args=(i,), daemon=True)
            worker.start()
            self.worker_threads.append(worker)
        
        logger.info(f"Enhanced agent core started with {self.max_workers} workers")
    
    def stop(self):
        """Stop the enhanced agent."""
        self.is_running = False
        
        # Wait for workers to finish
        for worker in self.worker_threads:
            worker.join(timeout=5.0)
        
        self.worker_threads.clear()
        logger.info("Enhanced agent core stopped")
    
    def submit_task(self, user_input: str, context: Optional[Dict[str, Any]] = None, priority: int = 5) -> str:
        """Submit a new task with enhanced options."""
        task_id = str(uuid.uuid4())
        task = AgentTask(
            id=task_id,
            user_input=user_input,
            context=context or {},
            priority=priority
        )
        
        # Estimate task duration based on input complexity and tool requirements
        task.estimated_duration = self._estimate_task_duration(user_input)
        
        self.active_tasks[task_id] = task
        self.task_queue.put(task)
        
        logger.info(f"Submitted enhanced task {task_id}: {user_input[:100]}... (priority: {priority})")
        return task_id
    
    def get_task_status(self, task_id: str) -> Optional[AgentTask]:
        """Get enhanced task status."""
        return self.active_tasks.get(task_id) or self.completed_tasks.get(task_id)
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get comprehensive performance metrics."""
        uptime = time.time() - self.performance_metrics['uptime_start']
        
        return {
            **self.performance_metrics,
            'uptime_seconds': uptime,
            'active_tasks': len(self.active_tasks),
            'completed_tasks': len(self.completed_tasks),
            'queue_size': self.task_queue.qsize(),
            'worker_threads': len(self.worker_threads),
            'context_summary': self.context_manager.get_context_summary(),
            'tool_statistics': self.tool_registry.usage_statistics
        }
    
    def _estimate_task_duration(self, user_input: str) -> float:
        """Estimate task duration based on input analysis."""
        # Simple estimation based on input length and complexity
        base_time = 5.0  # 5 seconds base
        
        # Add time based on input length
        length_factor = len(user_input) / 100.0
        
        # Add time based on detected complexity
        complexity_keywords = {
            'create': 30.0,
            'build': 45.0,
            'develop': 60.0,
            'analyze': 20.0,
            'research': 40.0,
            'download': 15.0,
            'convert': 10.0
        }
        
        complexity_time = 0.0
        user_input_lower = user_input.lower()
        for keyword, time_add in complexity_keywords.items():
            if keyword in user_input_lower:
                complexity_time += time_add
        
        return base_time + length_factor + complexity_time
    
    def _worker_loop(self, worker_id: int):
        """Enhanced worker loop with better error handling and performance tracking."""
        logger.info(f"Worker {worker_id} started")
        
        while self.is_running:
            try:
                # Get next task with timeout
                task = self.task_queue.get(timeout=1.0)
                self._process_enhanced_task(task, worker_id)
                self.task_queue.task_done()
                
            except Empty:
                continue
            except Exception as e:
                logger.error(f"Error in worker {worker_id}: {e}")
        
        logger.info(f"Worker {worker_id} stopped")
    
    def _process_enhanced_task(self, task: AgentTask, worker_id: int):
        """Process a single task with enhanced capabilities."""
        start_time = time.time()
        
        try:
            task.status = TaskStatus.RUNNING
            task.started_at = start_time
            
            logger.info(f"Worker {worker_id} processing task {task.id}")
            
            # Add user input to conversation history
            self.context_manager.add_message("user", task.user_input, {"task_id": task.id})
            
            # Enhanced input analysis with context
            analysis_result = self._analyze_enhanced_input(task.user_input, task.context)
            
            # Get tool recommendations
            recommendations = self.tool_registry.get_tool_recommendations({
                'user_input': task.user_input,
                'context': task.context,
                'analysis': analysis_result
            })
            
            # Execute actions with enhanced orchestration
            results = []
            for action in analysis_result['actions']:
                step_start = time.time()
                step_result = self._execute_enhanced_action(action, task.context)
                step_duration = time.time() - step_start
                
                # Update tool performance metrics
                if 'tool' in action:
                    self.tool_registry.update_performance_metrics(action['tool'], step_result)
                
                results.append(step_result)
                task.steps.append({
                    "action": action,
                    "result": asdict(step_result),
                    "timestamp": time.time(),
                    "duration": step_duration,
                    "worker_id": worker_id
                })
                
                # Check for task cancellation
                if task.status == TaskStatus.CANCELLED:
                    break
            
            # Generate enhanced response
            response = self._generate_enhanced_response(task.user_input, results, analysis_result)
            
            # Add response to conversation history
            self.context_manager.add_message("assistant", response, {
                "task_id": task.id,
                "worker_id": worker_id,
                "execution_time": time.time() - start_time
            })
            
            # Complete task
            task.status = TaskStatus.COMPLETED
            task.completed_at = time.time()
            task.actual_duration = task.completed_at - start_time
            task.result = {
                "response": response,
                "actions_executed": len(analysis_result['actions']),
                "results": [asdict(r) for r in results],
                "analysis": analysis_result,
                "recommendations": recommendations,
                "performance": {
                    "estimated_duration": task.estimated_duration,
                    "actual_duration": task.actual_duration,
                    "worker_id": worker_id
                }
            }
            
            # Update performance metrics
            self.performance_metrics['total_tasks'] += 1
            self.performance_metrics['successful_tasks'] += 1
            
            # Update average task time
            total_time = (self.performance_metrics['average_task_time'] * 
                         (self.performance_metrics['total_tasks'] - 1) + task.actual_duration)
            self.performance_metrics['average_task_time'] = total_time / self.performance_metrics['total_tasks']
            
            logger.info(f"Worker {worker_id} completed task {task.id} in {task.actual_duration:.2f}s")
            
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error = str(e)
            task.completed_at = time.time()
            task.actual_duration = task.completed_at - start_time
            
            self.performance_metrics['total_tasks'] += 1
            self.performance_metrics['failed_tasks'] += 1
            
            logger.error(f"Worker {worker_id} failed task {task.id}: {e}")
        
        finally:
            # Move task to completed tasks
            if task.id in self.active_tasks:
                del self.active_tasks[task.id]
            self.completed_tasks[task.id] = task
            
            # Maintain completed tasks history size
            if len(self.completed_tasks) > 1000:
                oldest_tasks = sorted(self.completed_tasks.items(), key=lambda x: x[1].completed_at or 0)
                for task_id, _ in oldest_tasks[:100]:
                    del self.completed_tasks[task_id]
    
    def _analyze_enhanced_input(self, user_input: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Enhanced input analysis with better intent recognition."""
        # This is a more sophisticated version of the original analysis
        # In a real implementation, this would use NLP libraries
        
        actions = []
        input_lower = user_input.lower()
        
        # Enhanced pattern matching with confidence scoring
        patterns = {
            'web_navigation': {
                'patterns': [r'navigate to (.+)', r'go to (.+)', r'visit (.+)', r'open (.+)'],
                'keywords': ['navigate', 'go to', 'visit', 'open', 'browse'],
                'confidence_threshold': 0.7
            },
            'search': {
                'patterns': [r'search (?:for )?(.+)', r'find (.+)', r'look for (.+)'],
                'keywords': ['search', 'find', 'look for', 'google'],
                'confidence_threshold': 0.8
            },
            'file_operations': {
                'patterns': [r'list (?:files )?(?:in )?(.+)', r'create file (.+)', r'delete (.+)'],
                'keywords': ['list', 'create', 'delete', 'file', 'directory', 'folder'],
                'confidence_threshold': 0.8
            },
            'media_processing': {
                'patterns': [r'download (.+)', r'resize image (.+)', r'convert (.+)'],
                'keywords': ['download', 'resize', 'convert', 'image', 'video', 'audio'],
                'confidence_threshold': 0.7
            },
            'development': {
                'patterns': [r'create (?:website|app|game) (.+)', r'build (.+)', r'develop (.+)'],
                'keywords': ['create', 'build', 'develop', 'website', 'app', 'game'],
                'confidence_threshold': 0.8
            }
        }
        
        detected_intents = []
        
        for intent, config in patterns.items():
            confidence = 0.0
            matched_params = {}
            
            # Pattern matching
            for pattern in config['patterns']:
                match = re.search(pattern, input_lower)
                if match:
                    confidence += 0.5
                    matched_params['extracted'] = match.groups()
                    break
            
            # Keyword matching
            keyword_matches = sum(1 for keyword in config['keywords'] if keyword in input_lower)
            confidence += (keyword_matches / len(config['keywords'])) * 0.5
            
            if confidence >= config['confidence_threshold']:
                detected_intents.append({
                    'intent': intent,
                    'confidence': confidence,
                    'params': matched_params
                })
        
        # Sort by confidence
        detected_intents.sort(key=lambda x: x['confidence'], reverse=True)
        
        # Generate actions based on detected intents
        if detected_intents:
            primary_intent = detected_intents[0]
            actions = self._generate_actions_for_intent(primary_intent, user_input, context)
        else:
            # Fallback to echo
            actions = [{
                "tool": "echo",
                "params": {"text": f"I understand you said: {user_input}. I can help with web browsing, file operations, media processing, development, and more!"}
            }]
        
        return {
            'detected_intents': detected_intents,
            'actions': actions,
            'analysis_confidence': detected_intents[0]['confidence'] if detected_intents else 0.0,
            'context_used': bool(context),
            'input_complexity': len(user_input.split()),
            'timestamp': time.time()
        }
    
    def _generate_actions_for_intent(self, intent_data: Dict[str, Any], user_input: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate specific actions based on detected intent."""
        intent = intent_data['intent']
        params = intent_data.get('params', {})
        
        if intent == 'web_navigation':
            # Extract URL or generate search
            url_pattern = r'https?://[^\s]+'
            urls = re.findall(url_pattern, user_input)
            if urls:
                return [{"tool": "navigate", "params": {"url": urls[0]}}]
            elif 'google' in user_input.lower():
                return [{"tool": "navigate", "params": {"url": "https://www.google.com"}}]
        
        elif intent == 'search':
            # Extract search query
            query = None
            if 'extracted' in params:
                query = params['extracted'][0] if params['extracted'] else None
            
            if not query:
                # Fallback extraction
                search_patterns = [r'search (?:for )?(.+)', r'find (.+)', r'look for (.+)']
                for pattern in search_patterns:
                    match = re.search(pattern, user_input.lower())
                    if match:
                        query = match.group(1).strip()
                        break
            
            if query:
                return [{"tool": "search_google", "params": {"query": query}}]
        
        elif intent == 'file_operations':
            if 'list' in user_input.lower():
                return [{"tool": "list_directory", "params": {"directory_path": "."}}]
        
        elif intent == 'media_processing':
            if 'download' in user_input.lower():
                url_pattern = r'https?://[^\s]+'
                urls = re.findall(url_pattern, user_input)
                if urls:
                    if 'youtube' in urls[0]:
                        return [{"tool": "download_youtube", "params": {"url": urls[0], "output_path": "downloads/"}}]
                    else:
                        return [{"tool": "download_file", "params": {"url": urls[0], "output_path": "downloads/file"}}]
        
        elif intent == 'development':
            if 'website' in user_input.lower():
                return [{"tool": "create_html_website", "params": {"project_name": "my_website", "template": "basic"}}]
            elif 'react' in user_input.lower():
                return [{"tool": "create_react_app", "params": {"project_name": "my_react_app"}}]
            elif 'game' in user_input.lower():
                return [{"tool": "create_2d_game", "params": {"project_name": "my_game", "game_type": "platformer"}}]
        
        # Default fallback
        return [{"tool": "echo", "params": {"text": f"Detected intent: {intent}, but couldn't generate specific actions. Please provide more details."}}]
    
    def _execute_enhanced_action(self, action: Dict[str, Any], context: Dict[str, Any]) -> ToolResult:
        """Execute action with enhanced error handling and context passing."""
        tool_name = action.get("tool")
        params = action.get("params", {})
        
        if not tool_name:
            return ToolResult(success=False, error="No tool specified in action")
        
        tool_func = self.tool_registry.get_tool(tool_name)
        if not tool_func:
            return ToolResult(success=False, error=f"Tool '{tool_name}' not found")
        
        try:
            start_time = time.time()
            
            # Add context to params if tool supports it
            tool_metadata = self.tool_registry.get_metadata(tool_name)
            if tool_metadata and 'context' in tool_metadata.optional_params:
                params['context'] = context
            
            # Execute tool with timeout
            result = tool_func(**params)
            execution_time = time.time() - start_time
            
            # Ensure result is ToolResult
            if not isinstance(result, ToolResult):
                result = ToolResult(success=True, data=result, execution_time=execution_time)
            else:
                result.execution_time = execution_time
            
            # Add performance metrics
            result.performance_metrics = {
                'tool_name': tool_name,
                'execution_time': execution_time,
                'timestamp': time.time()
            }
            
            return result
        
        except Exception as e:
            return ToolResult(
                success=False,
                error=str(e),
                execution_time=time.time() - start_time,
                metadata={'tool_name': tool_name, 'exception_type': type(e).__name__}
            )
    
    def _generate_enhanced_response(self, user_input: str, results: List[ToolResult], analysis: Dict[str, Any]) -> str:
        """Generate enhanced response with better formatting and context awareness."""
        if not results:
            return "I couldn't process your request. Please try again with more specific instructions."
        
        successful_results = [r for r in results if r.success]
        failed_results = [r for r in results if not r.success]
        
        response_parts = []
        
        # Add analysis summary if confidence is low
        if analysis.get('analysis_confidence', 0) < 0.7:
            response_parts.append(f"I detected your intent with {analysis.get('analysis_confidence', 0):.1%} confidence.")
        
        # Process successful results
        if successful_results:
            for i, result in enumerate(successful_results):
                if result.data:
                    if isinstance(result.data, dict):
                        if "result" in result.data:
                            response_parts.append(str(result.data["result"]))
                        else:
                            # Format dict data nicely
                            formatted_data = self._format_result_data(result.data)
                            response_parts.append(formatted_data)
                    else:
                        response_parts.append(str(result.data))
                
                # Add performance info for long-running tasks
                if result.execution_time > 5.0:
                    response_parts.append(f"(Completed in {result.execution_time:.1f} seconds)")
        
        # Process failed results
        if failed_results:
            error_summary = f"Encountered {len(failed_results)} error(s):"
            for result in failed_results:
                if result.error:
                    error_summary += f"\n- {result.error}"
            response_parts.append(error_summary)
        
        # Add suggestions based on analysis
        if analysis.get('detected_intents'):
            primary_intent = analysis['detected_intents'][0]['intent']
            suggestions = self._get_suggestions_for_intent(primary_intent)
            if suggestions:
                response_parts.append(f"\nSuggestions: {suggestions}")
        
        final_response = "\n\n".join(response_parts) if response_parts else "Task completed."
        
        # Add context about available capabilities
        if not successful_results or analysis.get('analysis_confidence', 0) < 0.5:
            final_response += "\n\nI can help with web browsing, file operations, media processing, development (websites, apps, games), research, and more! Try being more specific about what you'd like me to do."
        
        return final_response
    
    def _format_result_data(self, data: Dict[str, Any]) -> str:
        """Format result data for better readability."""
        if not isinstance(data, dict):
            return str(data)
        
        formatted_parts = []
        
        for key, value in data.items():
            if key in ['success', 'error', 'result']:
                continue  # Skip these as they're handled elsewhere
            
            if isinstance(value, (list, dict)):
                if len(str(value)) > 100:
                    formatted_parts.append(f"{key}: [Complex data structure]")
                else:
                    formatted_parts.append(f"{key}: {value}")
            else:
                formatted_parts.append(f"{key}: {value}")
        
        return ", ".join(formatted_parts) if formatted_parts else str(data)
    
    def _get_suggestions_for_intent(self, intent: str) -> str:
        """Get helpful suggestions based on detected intent."""
        suggestions = {
            'web_navigation': "Try 'navigate to https://example.com' or 'open google.com'",
            'search': "Try 'search for Python tutorials' or 'find information about AI'",
            'file_operations': "Try 'list files in Documents' or 'create directory projects'",
            'media_processing': "Try 'download https://youtube.com/watch?v=...' or 'resize image photo.jpg'",
            'development': "Try 'create website portfolio' or 'build React app dashboard'"
        }
        
        return suggestions.get(intent, "")

# Global enhanced agent instance
enhanced_agent_core = EnhancedAgentCore()

if __name__ == "__main__":
    # Example usage
    agent = EnhancedAgentCore()
    agent.start()
    
    try:
        # Submit some test tasks
        task1 = agent.submit_task("echo hello world")
        task2 = agent.submit_task("list files in current directory")
        task3 = agent.submit_task("get context summary", priority=8)
        
        # Wait a bit for processing
        time.sleep(2)
        
        # Check results
        for task_id in [task1, task2, task3]:
            task = agent.get_task_status(task_id)
            if task:
                print(f"Task {task_id}: {task.status.value}")
                if task.result:
                    print(f"Response: {task.result.get('response', 'No response')}")
        
        # Show performance metrics
        metrics = agent.get_performance_metrics()
        print(f"\nPerformance: {metrics}")
        
    finally:
        agent.stop()

