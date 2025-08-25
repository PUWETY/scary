"""
Enhanced Web Automation Tools
Provides comprehensive web browsing, scraping, and automation capabilities.
"""

import asyncio
import json
import logging
import os
import time
import requests
from typing import Dict, List, Any, Optional, Union
from urllib.parse import urljoin, urlparse
import re
from pathlib import Path

try:
    from playwright.async_api import async_playwright, Browser, Page, BrowserContext
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    logging.warning("Playwright not available. Web automation features will be limited.")

try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False
    logging.warning("BeautifulSoup not available. HTML parsing will be limited.")

try:
    import selenium
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options as ChromeOptions
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    logging.warning("Selenium not available. Fallback web automation will be limited.")

from enhanced_agent_core import ToolMetadata, ToolResult, ToolCategory

logger = logging.getLogger(__name__)

class EnhancedWebAutomation:
    """Enhanced web automation with multiple browser engines and intelligent features."""
    
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
    async def initialize_browser(self, headless: bool = True, browser_type: str = "chromium"):
        """Initialize browser with enhanced configuration."""
        if not PLAYWRIGHT_AVAILABLE:
            raise RuntimeError("Playwright not available for browser automation")
        
        playwright = await async_playwright().start()
        
        browser_options = {
            "headless": headless,
            "args": [
                "--no-sandbox",
                "--disable-blink-features=AutomationControlled",
                "--disable-web-security",
                "--disable-features=VizDisplayCompositor"
            ]
        }
        
        if browser_type == "chromium":
            self.browser = await playwright.chromium.launch(**browser_options)
        elif browser_type == "firefox":
            self.browser = await playwright.firefox.launch(**browser_options)
        elif browser_type == "webkit":
            self.browser = await playwright.webkit.launch(**browser_options)
        else:
            raise ValueError(f"Unsupported browser type: {browser_type}")
        
        # Create context with enhanced settings
        self.context = await self.browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            java_script_enabled=True,
            accept_downloads=True
        )
        
        self.page = await self.context.new_page()
        
        # Set up intelligent request interception
        await self.page.route("**/*", self._handle_route)
        
        logger.info(f"Initialized {browser_type} browser in {'headless' if headless else 'headed'} mode")
    
    async def _handle_route(self, route, request):
        """Intelligent request handling with filtering and optimization."""
        # Block unnecessary resources for faster loading
        resource_type = request.resource_type
        if resource_type in ["image", "media", "font", "stylesheet"] and "block_resources" in os.environ:
            await route.abort()
        else:
            await route.continue_()
    
    async def navigate_to_url(self, url: str, wait_for: str = "networkidle", timeout: int = 30000) -> ToolResult:
        """Enhanced navigation with intelligent waiting and error handling."""
        try:
            if not self.page:
                await self.initialize_browser()
            
            start_time = time.time()
            
            # Navigate with enhanced options
            response = await self.page.goto(
                url,
                wait_until=wait_for,
                timeout=timeout
            )
            
            # Check response status
            if response and response.status >= 400:
                return ToolResult(
                    success=False,
                    error=f"HTTP {response.status}: Failed to load {url}",
                    metadata={"status_code": response.status, "url": url}
                )
            
            # Wait for page to be fully loaded
            await self.page.wait_for_load_state("domcontentloaded")
            
            # Get page information
            title = await self.page.title()
            current_url = self.page.url
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "url": current_url,
                    "title": title,
                    "status_code": response.status if response else 200,
                    "load_time": execution_time
                },
                execution_time=execution_time,
                metadata={"navigation": "successful", "final_url": current_url}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Navigation failed: {str(e)}",
                metadata={"url": url, "error_type": type(e).__name__}
            )
    
    async def extract_page_content(self, include_links: bool = True, include_images: bool = True) -> ToolResult:
        """Extract comprehensive page content with intelligent parsing."""
        try:
            if not self.page:
                return ToolResult(success=False, error="No active page. Navigate to a URL first.")
            
            start_time = time.time()
            
            # Get basic page info
            title = await self.page.title()
            url = self.page.url
            
            # Extract text content
            text_content = await self.page.inner_text("body")
            
            # Extract structured content
            content_data = {
                "title": title,
                "url": url,
                "text_content": text_content,
                "word_count": len(text_content.split()),
                "char_count": len(text_content)
            }
            
            # Extract links if requested
            if include_links:
                links = await self.page.evaluate("""
                    () => {
                        const links = Array.from(document.querySelectorAll('a[href]'));
                        return links.map(link => ({
                            text: link.innerText.trim(),
                            href: link.href,
                            title: link.title || null
                        })).filter(link => link.text && link.href);
                    }
                """)
                content_data["links"] = links
                content_data["link_count"] = len(links)
            
            # Extract images if requested
            if include_images:
                images = await self.page.evaluate("""
                    () => {
                        const images = Array.from(document.querySelectorAll('img[src]'));
                        return images.map(img => ({
                            src: img.src,
                            alt: img.alt || null,
                            title: img.title || null,
                            width: img.naturalWidth || null,
                            height: img.naturalHeight || null
                        }));
                    }
                """)
                content_data["images"] = images
                content_data["image_count"] = len(images)
            
            # Extract metadata
            metadata = await self.page.evaluate("""
                () => {
                    const metas = Array.from(document.querySelectorAll('meta'));
                    const metaData = {};
                    metas.forEach(meta => {
                        const name = meta.getAttribute('name') || meta.getAttribute('property');
                        const content = meta.getAttribute('content');
                        if (name && content) {
                            metaData[name] = content;
                        }
                    });
                    return metaData;
                }
            """)
            content_data["metadata"] = metadata
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data=content_data,
                execution_time=execution_time,
                metadata={"extraction": "successful", "content_types": ["text", "links", "images", "metadata"]}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Content extraction failed: {str(e)}",
                metadata={"error_type": type(e).__name__}
            )
    
    async def search_google(self, query: str, num_results: int = 10) -> ToolResult:
        """Enhanced Google search with result parsing."""
        try:
            search_url = f"https://www.google.com/search?q={requests.utils.quote(query)}&num={num_results}"
            
            # Navigate to search results
            nav_result = await self.navigate_to_url(search_url)
            if not nav_result.success:
                return nav_result
            
            start_time = time.time()
            
            # Wait for search results to load
            await self.page.wait_for_selector("div#search", timeout=10000)
            
            # Extract search results
            results = await self.page.evaluate("""
                () => {
                    const results = [];
                    const searchResults = document.querySelectorAll('div.g');
                    
                    searchResults.forEach((result, index) => {
                        const titleElement = result.querySelector('h3');
                        const linkElement = result.querySelector('a');
                        const snippetElement = result.querySelector('.VwiC3b, .s3v9rd, .st');
                        
                        if (titleElement && linkElement) {
                            results.push({
                                position: index + 1,
                                title: titleElement.innerText,
                                url: linkElement.href,
                                snippet: snippetElement ? snippetElement.innerText : '',
                                domain: new URL(linkElement.href).hostname
                            });
                        }
                    });
                    
                    return results;
                }
            """)
            
            # Get search statistics
            stats_text = await self.page.inner_text("#result-stats").catch(lambda: "")
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "query": query,
                    "results": results,
                    "result_count": len(results),
                    "search_stats": stats_text,
                    "search_url": search_url
                },
                execution_time=execution_time,
                metadata={"search_engine": "google", "results_found": len(results)}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Google search failed: {str(e)}",
                metadata={"query": query, "error_type": type(e).__name__}
            )
    
    async def download_file(self, url: str, output_path: str, chunk_size: int = 8192) -> ToolResult:
        """Enhanced file download with progress tracking and validation."""
        try:
            start_time = time.time()
            
            # Create output directory if it doesn't exist
            output_dir = os.path.dirname(output_path)
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
            
            # Start download with streaming
            response = self.session.get(url, stream=True)
            response.raise_for_status()
            
            # Get file information
            content_length = response.headers.get('content-length')
            content_type = response.headers.get('content-type', 'unknown')
            file_size = int(content_length) if content_length else None
            
            # Download file
            downloaded_bytes = 0
            with open(output_path, 'wb') as file:
                for chunk in response.iter_content(chunk_size=chunk_size):
                    if chunk:
                        file.write(chunk)
                        downloaded_bytes += len(chunk)
            
            execution_time = time.time() - start_time
            
            # Verify download
            actual_size = os.path.getsize(output_path)
            download_successful = not file_size or actual_size == file_size
            
            return ToolResult(
                success=download_successful,
                data={
                    "url": url,
                    "output_path": output_path,
                    "file_size": actual_size,
                    "expected_size": file_size,
                    "content_type": content_type,
                    "download_speed": actual_size / execution_time if execution_time > 0 else 0
                },
                execution_time=execution_time,
                metadata={"download": "successful" if download_successful else "size_mismatch"}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Download failed: {str(e)}",
                metadata={"url": url, "output_path": output_path, "error_type": type(e).__name__}
            )
    
    async def fill_form(self, form_data: Dict[str, str], submit: bool = False) -> ToolResult:
        """Enhanced form filling with intelligent field detection."""
        try:
            if not self.page:
                return ToolResult(success=False, error="No active page. Navigate to a URL first.")
            
            start_time = time.time()
            filled_fields = []
            
            for field_name, value in form_data.items():
                try:
                    # Try multiple selectors for the field
                    selectors = [
                        f"input[name='{field_name}']",
                        f"input[id='{field_name}']",
                        f"textarea[name='{field_name}']",
                        f"textarea[id='{field_name}']",
                        f"select[name='{field_name}']",
                        f"select[id='{field_name}']"
                    ]
                    
                    field_filled = False
                    for selector in selectors:
                        try:
                            element = await self.page.wait_for_selector(selector, timeout=2000)
                            if element:
                                # Clear existing content and fill
                                await element.clear()
                                await element.fill(value)
                                filled_fields.append({"field": field_name, "selector": selector, "value": value})
                                field_filled = True
                                break
                        except:
                            continue
                    
                    if not field_filled:
                        logger.warning(f"Could not find field: {field_name}")
                
                except Exception as e:
                    logger.error(f"Error filling field {field_name}: {e}")
            
            # Submit form if requested
            if submit:
                try:
                    # Try to find and click submit button
                    submit_selectors = [
                        "input[type='submit']",
                        "button[type='submit']",
                        "button:has-text('Submit')",
                        "button:has-text('Send')",
                        "input[value*='Submit']"
                    ]
                    
                    for selector in submit_selectors:
                        try:
                            submit_button = await self.page.wait_for_selector(selector, timeout=2000)
                            if submit_button:
                                await submit_button.click()
                                await self.page.wait_for_load_state("networkidle", timeout=10000)
                                break
                        except:
                            continue
                
                except Exception as e:
                    logger.warning(f"Could not submit form: {e}")
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=len(filled_fields) > 0,
                data={
                    "filled_fields": filled_fields,
                    "total_fields": len(form_data),
                    "successful_fields": len(filled_fields),
                    "submitted": submit
                },
                execution_time=execution_time,
                metadata={"form_filling": "completed", "success_rate": len(filled_fields) / len(form_data)}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Form filling failed: {str(e)}",
                metadata={"error_type": type(e).__name__}
            )
    
    async def take_screenshot(self, output_path: str, full_page: bool = False) -> ToolResult:
        """Take enhanced screenshot with options."""
        try:
            if not self.page:
                return ToolResult(success=False, error="No active page. Navigate to a URL first.")
            
            start_time = time.time()
            
            # Create output directory if needed
            output_dir = os.path.dirname(output_path)
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
            
            # Take screenshot
            await self.page.screenshot(
                path=output_path,
                full_page=full_page,
                type="png"
            )
            
            # Get file info
            file_size = os.path.getsize(output_path)
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "screenshot_path": output_path,
                    "file_size": file_size,
                    "full_page": full_page,
                    "url": self.page.url,
                    "title": await self.page.title()
                },
                execution_time=execution_time,
                metadata={"screenshot": "successful"}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Screenshot failed: {str(e)}",
                metadata={"output_path": output_path, "error_type": type(e).__name__}
            )
    
    async def close_browser(self) -> ToolResult:
        """Close browser and clean up resources."""
        try:
            if self.page:
                await self.page.close()
                self.page = None
            
            if self.context:
                await self.context.close()
                self.context = None
            
            if self.browser:
                await self.browser.close()
                self.browser = None
            
            return ToolResult(
                success=True,
                data={"message": "Browser closed successfully"},
                metadata={"cleanup": "successful"}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Browser cleanup failed: {str(e)}",
                metadata={"error_type": type(e).__name__}
            )

# Global web automation instance
web_automation = EnhancedWebAutomation()

# Tool function wrappers for the registry
def navigate_to_url(url: str, wait_for: str = "networkidle", timeout: int = 30000, context: Dict[str, Any] = None) -> ToolResult:
    """Navigate to a URL with enhanced options."""
    return asyncio.run(web_automation.navigate_to_url(url, wait_for, timeout))

def extract_page_content(include_links: bool = True, include_images: bool = True, context: Dict[str, Any] = None) -> ToolResult:
    """Extract comprehensive page content."""
    return asyncio.run(web_automation.extract_page_content(include_links, include_images))

def search_google(query: str, num_results: int = 10, context: Dict[str, Any] = None) -> ToolResult:
    """Search Google and return results."""
    return asyncio.run(web_automation.search_google(query, num_results))

def download_file(url: str, output_path: str, chunk_size: int = 8192, context: Dict[str, Any] = None) -> ToolResult:
    """Download a file from URL."""
    return asyncio.run(web_automation.download_file(url, output_path, chunk_size))

def fill_form(form_data: Dict[str, str], submit: bool = False, context: Dict[str, Any] = None) -> ToolResult:
    """Fill and optionally submit a web form."""
    return asyncio.run(web_automation.fill_form(form_data, submit))

def take_screenshot(output_path: str, full_page: bool = False, context: Dict[str, Any] = None) -> ToolResult:
    """Take a screenshot of the current page."""
    return asyncio.run(web_automation.take_screenshot(output_path, full_page))

def close_browser(context: Dict[str, Any] = None) -> ToolResult:
    """Close the browser and clean up."""
    return asyncio.run(web_automation.close_browser())

# Enhanced tool definitions for registration
ENHANCED_TOOLS = [
    {
        "metadata": ToolMetadata(
            name="navigate",
            description="Navigate to a URL with intelligent waiting and error handling",
            category=ToolCategory.WEB_AUTOMATION,
            input_schema={
                "url": "string",
                "wait_for": "string",
                "timeout": "integer"
            },
            output_schema={
                "url": "string",
                "title": "string",
                "status_code": "integer",
                "load_time": "number"
            },
            required_params=["url"],
            optional_params=["wait_for", "timeout", "context"],
            tags=["web", "navigation", "browser"],
            examples=[
                {
                    "input": {"url": "https://www.google.com"},
                    "output": {"url": "https://www.google.com", "title": "Google", "status_code": 200}
                }
            ],
            performance_metrics={"average_load_time": 2.5},
            security_level="safe"
        ),
        "function": navigate_to_url
    },
    {
        "metadata": ToolMetadata(
            name="extract_content",
            description="Extract comprehensive content from the current web page",
            category=ToolCategory.WEB_AUTOMATION,
            input_schema={
                "include_links": "boolean",
                "include_images": "boolean"
            },
            output_schema={
                "title": "string",
                "text_content": "string",
                "links": "array",
                "images": "array",
                "metadata": "object"
            },
            required_params=[],
            optional_params=["include_links", "include_images", "context"],
            tags=["web", "scraping", "content", "extraction"],
            examples=[
                {
                    "input": {"include_links": True},
                    "output": {"title": "Example Page", "text_content": "Page content...", "links": []}
                }
            ],
            security_level="safe"
        ),
        "function": extract_page_content
    },
    {
        "metadata": ToolMetadata(
            name="search_google",
            description="Search Google and return structured results",
            category=ToolCategory.WEB_AUTOMATION,
            input_schema={
                "query": "string",
                "num_results": "integer"
            },
            output_schema={
                "query": "string",
                "results": "array",
                "result_count": "integer",
                "search_stats": "string"
            },
            required_params=["query"],
            optional_params=["num_results", "context"],
            tags=["search", "google", "research"],
            examples=[
                {
                    "input": {"query": "Python programming"},
                    "output": {"query": "Python programming", "results": [], "result_count": 10}
                }
            ],
            security_level="safe"
        ),
        "function": search_google
    },
    {
        "metadata": ToolMetadata(
            name="download_file",
            description="Download a file from URL with progress tracking",
            category=ToolCategory.WEB_AUTOMATION,
            input_schema={
                "url": "string",
                "output_path": "string",
                "chunk_size": "integer"
            },
            output_schema={
                "url": "string",
                "output_path": "string",
                "file_size": "integer",
                "content_type": "string"
            },
            required_params=["url", "output_path"],
            optional_params=["chunk_size", "context"],
            tags=["download", "file", "web"],
            examples=[
                {
                    "input": {"url": "https://example.com/file.pdf", "output_path": "downloads/file.pdf"},
                    "output": {"url": "https://example.com/file.pdf", "file_size": 1024}
                }
            ],
            security_level="moderate"
        ),
        "function": download_file
    },
    {
        "metadata": ToolMetadata(
            name="fill_form",
            description="Fill web forms with intelligent field detection",
            category=ToolCategory.WEB_AUTOMATION,
            input_schema={
                "form_data": "object",
                "submit": "boolean"
            },
            output_schema={
                "filled_fields": "array",
                "total_fields": "integer",
                "successful_fields": "integer",
                "submitted": "boolean"
            },
            required_params=["form_data"],
            optional_params=["submit", "context"],
            tags=["form", "automation", "input"],
            examples=[
                {
                    "input": {"form_data": {"name": "John", "email": "john@example.com"}},
                    "output": {"filled_fields": [], "total_fields": 2, "successful_fields": 2}
                }
            ],
            security_level="moderate"
        ),
        "function": fill_form
    },
    {
        "metadata": ToolMetadata(
            name="take_screenshot",
            description="Take a screenshot of the current web page",
            category=ToolCategory.WEB_AUTOMATION,
            input_schema={
                "output_path": "string",
                "full_page": "boolean"
            },
            output_schema={
                "screenshot_path": "string",
                "file_size": "integer",
                "full_page": "boolean",
                "url": "string"
            },
            required_params=["output_path"],
            optional_params=["full_page", "context"],
            tags=["screenshot", "image", "capture"],
            examples=[
                {
                    "input": {"output_path": "screenshots/page.png"},
                    "output": {"screenshot_path": "screenshots/page.png", "file_size": 2048}
                }
            ],
            security_level="safe"
        ),
        "function": take_screenshot
    },
    {
        "metadata": ToolMetadata(
            name="close_browser",
            description="Close the browser and clean up resources",
            category=ToolCategory.WEB_AUTOMATION,
            input_schema={},
            output_schema={
                "message": "string"
            },
            required_params=[],
            optional_params=["context"],
            tags=["cleanup", "browser", "close"],
            examples=[
                {
                    "input": {},
                    "output": {"message": "Browser closed successfully"}
                }
            ],
            security_level="safe"
        ),
        "function": close_browser
    }
]

