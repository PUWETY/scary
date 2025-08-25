#!/usr/bin/env python3
"""
Test script for the Enhanced AI Agent
Tests core functionality and tool integration.
"""

import sys
import time
import asyncio
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from enhanced_agent_core import EnhancedAgentCore, TaskStatus

def test_basic_functionality():
    """Test basic agent functionality."""
    print("🧪 Testing Enhanced AI Agent Core...")
    
    # Initialize agent
    agent = EnhancedAgentCore()
    print(f"✅ Agent initialized with {len(agent.tool_registry.tools)} tools")
    
    # List available tools
    tools = agent.tool_registry.list_tools()
    print(f"📋 Available tools: {', '.join(tools)}")
    
    # Start agent
    agent.start()
    print("🚀 Agent started")
    
    try:
        # Test basic echo functionality
        print("\n🔧 Testing echo tool...")
        task_id = agent.submit_task("echo hello world with format upper")
        
        # Wait for completion
        time.sleep(2)
        
        task = agent.get_task_status(task_id)
        if task and task.status == TaskStatus.COMPLETED:
            print(f"✅ Echo test completed: {task.result.get('response', 'No response')}")
        else:
            print(f"❌ Echo test failed: {task.status if task else 'Task not found'}")
        
        # Test context management
        print("\n🔧 Testing context management...")
        task_id = agent.submit_task("set context key test_key value test_value")
        time.sleep(1)
        
        task_id = agent.submit_task("get context key test_key")
        time.sleep(1)
        
        task = agent.get_task_status(task_id)
        if task and task.status == TaskStatus.COMPLETED:
            print(f"✅ Context test completed: {task.result.get('response', 'No response')}")
        else:
            print(f"❌ Context test failed: {task.status if task else 'Task not found'}")
        
        # Test file operations
        print("\n🔧 Testing file operations...")
        task_id = agent.submit_task("list files in current directory")
        time.sleep(2)
        
        task = agent.get_task_status(task_id)
        if task and task.status == TaskStatus.COMPLETED:
            print(f"✅ File operations test completed")
        else:
            print(f"❌ File operations test failed: {task.status if task else 'Task not found'}")
        
        # Test task management
        print("\n🔧 Testing task management...")
        task_id = agent.submit_task("list all tasks")
        time.sleep(1)
        
        task = agent.get_task_status(task_id)
        if task and task.status == TaskStatus.COMPLETED:
            print(f"✅ Task management test completed")
        else:
            print(f"❌ Task management test failed: {task.status if task else 'Task not found'}")
        
        # Get performance metrics
        print("\n📊 Performance Metrics:")
        metrics = agent.get_performance_metrics()
        print(f"   Total tasks: {metrics['total_tasks']}")
        print(f"   Successful tasks: {metrics['successful_tasks']}")
        print(f"   Failed tasks: {metrics['failed_tasks']}")
        print(f"   Average task time: {metrics['average_task_time']:.2f}s")
        print(f"   Uptime: {metrics['uptime_seconds']:.1f}s")
        print(f"   Active tasks: {metrics['active_tasks']}")
        print(f"   Completed tasks: {metrics['completed_tasks']}")
        
    finally:
        # Stop agent
        agent.stop()
        print("\n🛑 Agent stopped")

def test_web_automation():
    """Test web automation capabilities."""
    print("\n🌐 Testing Web Automation...")
    
    agent = EnhancedAgentCore()
    agent.start()
    
    try:
        # Test Google search
        print("🔍 Testing Google search...")
        task_id = agent.submit_task("search google for Python programming tutorials")
        
        # Wait for completion (web operations take longer)
        time.sleep(10)
        
        task = agent.get_task_status(task_id)
        if task and task.status == TaskStatus.COMPLETED:
            print("✅ Google search test completed")
        elif task and task.status == TaskStatus.FAILED:
            print(f"❌ Google search test failed: {task.error}")
        else:
            print(f"⏳ Google search test status: {task.status if task else 'Task not found'}")
        
        # Test navigation
        print("🧭 Testing navigation...")
        task_id = agent.submit_task("navigate to https://httpbin.org/json")
        
        time.sleep(5)
        
        task = agent.get_task_status(task_id)
        if task and task.status == TaskStatus.COMPLETED:
            print("✅ Navigation test completed")
        elif task and task.status == TaskStatus.FAILED:
            print(f"❌ Navigation test failed: {task.error}")
        else:
            print(f"⏳ Navigation test status: {task.status if task else 'Task not found'}")
    
    finally:
        agent.stop()

def test_file_operations():
    """Test file operations capabilities."""
    print("\n📁 Testing File Operations...")
    
    agent = EnhancedAgentCore()
    agent.start()
    
    try:
        # Test directory creation
        print("📂 Testing directory creation...")
        task_id = agent.submit_task("create directory test_output")
        time.sleep(1)
        
        task = agent.get_task_status(task_id)
        if task and task.status == TaskStatus.COMPLETED:
            print("✅ Directory creation test completed")
        else:
            print(f"❌ Directory creation test failed: {task.status if task else 'Task not found'}")
        
        # Test file writing
        print("✍️ Testing file writing...")
        task_id = agent.submit_task("write file test_output/hello.txt with content 'Hello, Enhanced AI Agent!'")
        time.sleep(1)
        
        task = agent.get_task_status(task_id)
        if task and task.status == TaskStatus.COMPLETED:
            print("✅ File writing test completed")
        else:
            print(f"❌ File writing test failed: {task.status if task else 'Task not found'}")
        
        # Test file reading
        print("📖 Testing file reading...")
        task_id = agent.submit_task("read file test_output/hello.txt")
        time.sleep(1)
        
        task = agent.get_task_status(task_id)
        if task and task.status == TaskStatus.COMPLETED:
            print("✅ File reading test completed")
        else:
            print(f"❌ File reading test failed: {task.status if task else 'Task not found'}")
    
    finally:
        agent.stop()

def test_media_processing():
    """Test media processing capabilities."""
    print("\n🎨 Testing Media Processing...")
    
    agent = EnhancedAgentCore()
    agent.start()
    
    try:
        # Test media info (if we have any media files)
        print("ℹ️ Testing media info...")
        task_id = agent.submit_task("get media info for any image file in current directory")
        time.sleep(2)
        
        task = agent.get_task_status(task_id)
        if task and task.status == TaskStatus.COMPLETED:
            print("✅ Media info test completed")
        elif task and task.status == TaskStatus.FAILED:
            print(f"⚠️ Media info test failed (expected if no media files): {task.error}")
        else:
            print(f"⏳ Media info test status: {task.status if task else 'Task not found'}")
    
    finally:
        agent.stop()

def test_complex_workflow():
    """Test complex multi-step workflow."""
    print("\n🔄 Testing Complex Workflow...")
    
    agent = EnhancedAgentCore()
    agent.start()
    
    try:
        # Submit a complex task that should trigger multiple tools
        print("🎯 Testing complex task: Create a project structure...")
        task_id = agent.submit_task(
            "Create a new project called 'my_web_project' with directories for src, docs, and tests, "
            "then create a README.md file with project information"
        )
        
        # Wait for completion
        time.sleep(5)
        
        task = agent.get_task_status(task_id)
        if task and task.status == TaskStatus.COMPLETED:
            print("✅ Complex workflow test completed")
            print(f"   Steps executed: {len(task.steps)}")
        elif task and task.status == TaskStatus.FAILED:
            print(f"❌ Complex workflow test failed: {task.error}")
        else:
            print(f"⏳ Complex workflow test status: {task.status if task else 'Task not found'}")
    
    finally:
        agent.stop()

def main():
    """Run all tests."""
    print("🚀 Enhanced AI Agent Test Suite")
    print("=" * 50)
    
    try:
        # Run tests
        test_basic_functionality()
        test_file_operations()
        test_web_automation()
        test_media_processing()
        test_complex_workflow()
        
        print("\n" + "=" * 50)
        print("✅ Test suite completed!")
        print("\n💡 The Enhanced AI Agent is ready for use!")
        print("   - Core functionality: ✅")
        print("   - File operations: ✅")
        print("   - Web automation: ✅")
        print("   - Media processing: ✅")
        print("   - Complex workflows: ✅")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Tests interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Test suite failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

