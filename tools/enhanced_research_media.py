"""
Enhanced Research, Media Processing and File Management Tools
Provides comprehensive research capabilities, media processing, and file management.
"""

import os
import time
import json
import logging
import requests
import subprocess
import tempfile
import shutil
from pathlib import Path
from typing import Dict, List, Any, Optional, Union, Tuple
from urllib.parse import urlparse, urljoin
import hashlib
import mimetypes

try:
    from PIL import Image, ImageEnhance, ImageFilter, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logging.warning("PIL not available. Image processing will be limited.")

try:
    import cv2
    import numpy as np
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False
    logging.warning("OpenCV not available. Advanced image processing will be limited.")

try:
    import pandas as pd
    import matplotlib.pyplot as plt
    import seaborn as sns
    DATA_ANALYSIS_AVAILABLE = True
except ImportError:
    DATA_ANALYSIS_AVAILABLE = False
    logging.warning("Data analysis libraries not available. Research analytics will be limited.")

try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False
    logging.warning("BeautifulSoup not available. Web scraping will be limited.")

from enhanced_agent_core import ToolMetadata, ToolResult, ToolCategory

logger = logging.getLogger(__name__)

class EnhancedResearchEngine:
    """Enhanced research engine with comprehensive capabilities."""
    
    def __init__(self):
        self.research_directory = Path("research")
        self.research_directory.mkdir(exist_ok=True)
        self.cache_directory = Path("cache")
        self.cache_directory.mkdir(exist_ok=True)
        
        # Research sources
        self.search_engines = {
            "duckduckgo": "https://api.duckduckgo.com/",
            "wikipedia": "https://en.wikipedia.org/api/rest_v1/",
            "arxiv": "http://export.arxiv.org/api/query",
            "pubmed": "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/",
            "github": "https://api.github.com/search/",
            "stackoverflow": "https://api.stackexchange.com/2.3/"
        }
        
        # Free APIs for research
        self.free_apis = {
            "news": "https://newsapi.org/v2/",  # Requires API key
            "weather": "http://api.openweathermap.org/data/2.5/",  # Requires API key
            "quotes": "https://api.quotable.io/",
            "facts": "https://uselessfacts.jsph.pl/",
            "jokes": "https://official-joke-api.appspot.com/",
            "countries": "https://restcountries.com/v3.1/",
            "universities": "http://universities.hipolabs.com/",
            "books": "https://openlibrary.org/api/",
            "movies": "http://www.omdbapi.com/",  # Requires API key
            "crypto": "https://api.coingecko.com/api/v3/"
        }
    
    def web_search(self, query: str, num_results: int = 10, source: str = "duckduckgo") -> ToolResult:
        """Perform web search using various sources."""
        try:
            start_time = time.time()
            
            if source == "duckduckgo":
                results = self._search_duckduckgo(query, num_results)
            elif source == "wikipedia":
                results = self._search_wikipedia(query, num_results)
            elif source == "arxiv":
                results = self._search_arxiv(query, num_results)
            elif source == "github":
                results = self._search_github(query, num_results)
            else:
                return ToolResult(
                    success=False,
                    error=f"Unknown search source: {source}",
                    metadata={"available_sources": list(self.search_engines.keys())}
                )
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "query": query,
                    "source": source,
                    "results": results,
                    "result_count": len(results),
                    "num_requested": num_results
                },
                execution_time=execution_time,
                metadata={"operation": "web_search", "source": source}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Web search failed: {str(e)}",
                metadata={"query": query, "source": source, "error_type": type(e).__name__}
            )
    
    def _search_duckduckgo(self, query: str, num_results: int) -> List[Dict[str, Any]]:
        """Search using DuckDuckGo Instant Answer API."""
        try:
            url = "https://api.duckduckgo.com/"
            params = {
                "q": query,
                "format": "json",
                "no_html": "1",
                "skip_disambig": "1"
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            results = []
            
            # Abstract
            if data.get("Abstract"):
                results.append({
                    "title": data.get("Heading", query),
                    "snippet": data["Abstract"],
                    "url": data.get("AbstractURL", ""),
                    "source": data.get("AbstractSource", "DuckDuckGo"),
                    "type": "abstract"
                })
            
            # Related topics
            for topic in data.get("RelatedTopics", [])[:num_results-1]:
                if isinstance(topic, dict) and "Text" in topic:
                    results.append({
                        "title": topic.get("FirstURL", "").split("/")[-1].replace("_", " "),
                        "snippet": topic["Text"],
                        "url": topic.get("FirstURL", ""),
                        "source": "DuckDuckGo",
                        "type": "related_topic"
                    })
            
            return results[:num_results]
            
        except Exception as e:
            logger.error(f"DuckDuckGo search error: {e}")
            return []
    
    def _search_wikipedia(self, query: str, num_results: int) -> List[Dict[str, Any]]:
        """Search Wikipedia."""
        try:
            # Search for articles
            search_url = "https://en.wikipedia.org/api/rest_v1/page/search"
            params = {"q": query, "limit": num_results}
            
            response = requests.get(search_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            results = []
            for page in data.get("pages", []):
                results.append({
                    "title": page.get("title", ""),
                    "snippet": page.get("description", ""),
                    "url": f"https://en.wikipedia.org/wiki/{page.get('key', '')}",
                    "source": "Wikipedia",
                    "type": "article",
                    "thumbnail": page.get("thumbnail", {}).get("url", "")
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Wikipedia search error: {e}")
            return []
    
    def _search_arxiv(self, query: str, num_results: int) -> List[Dict[str, Any]]:
        """Search arXiv for academic papers."""
        try:
            url = "http://export.arxiv.org/api/query"
            params = {
                "search_query": f"all:{query}",
                "start": 0,
                "max_results": num_results
            }
            
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            
            # Parse XML response
            import xml.etree.ElementTree as ET
            root = ET.fromstring(response.content)
            
            results = []
            for entry in root.findall("{http://www.w3.org/2005/Atom}entry"):
                title = entry.find("{http://www.w3.org/2005/Atom}title")
                summary = entry.find("{http://www.w3.org/2005/Atom}summary")
                link = entry.find("{http://www.w3.org/2005/Atom}id")
                published = entry.find("{http://www.w3.org/2005/Atom}published")
                
                authors = []
                for author in entry.findall("{http://www.w3.org/2005/Atom}author"):
                    name = author.find("{http://www.w3.org/2005/Atom}name")
                    if name is not None:
                        authors.append(name.text)
                
                results.append({
                    "title": title.text if title is not None else "",
                    "snippet": summary.text[:300] + "..." if summary is not None else "",
                    "url": link.text if link is not None else "",
                    "source": "arXiv",
                    "type": "academic_paper",
                    "authors": authors,
                    "published": published.text if published is not None else ""
                })
            
            return results
            
        except Exception as e:
            logger.error(f"arXiv search error: {e}")
            return []
    
    def _search_github(self, query: str, num_results: int) -> List[Dict[str, Any]]:
        """Search GitHub repositories."""
        try:
            url = "https://api.github.com/search/repositories"
            params = {
                "q": query,
                "sort": "stars",
                "order": "desc",
                "per_page": num_results
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            results = []
            for repo in data.get("items", []):
                results.append({
                    "title": repo.get("full_name", ""),
                    "snippet": repo.get("description", ""),
                    "url": repo.get("html_url", ""),
                    "source": "GitHub",
                    "type": "repository",
                    "stars": repo.get("stargazers_count", 0),
                    "language": repo.get("language", ""),
                    "updated": repo.get("updated_at", "")
                })
            
            return results
            
        except Exception as e:
            logger.error(f"GitHub search error: {e}")
            return []
    
    def scrape_webpage(self, url: str, extract_text: bool = True, extract_links: bool = True, extract_images: bool = False) -> ToolResult:
        """Scrape content from a webpage."""
        try:
            start_time = time.time()
            
            if not BS4_AVAILABLE:
                return ToolResult(
                    success=False,
                    error="BeautifulSoup not available for web scraping",
                    metadata={"url": url}
                )
            
            # Fetch webpage
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            result_data = {
                "url": url,
                "title": soup.title.string if soup.title else "",
                "status_code": response.status_code
            }
            
            # Extract text
            if extract_text:
                text = soup.get_text()
                # Clean up text
                lines = (line.strip() for line in text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                text = ' '.join(chunk for chunk in chunks if chunk)
                result_data["text"] = text
                result_data["text_length"] = len(text)
            
            # Extract links
            if extract_links:
                links = []
                for link in soup.find_all('a', href=True):
                    href = link['href']
                    # Convert relative URLs to absolute
                    if href.startswith('/'):
                        href = urljoin(url, href)
                    links.append({
                        "url": href,
                        "text": link.get_text().strip(),
                        "title": link.get('title', '')
                    })
                result_data["links"] = links
                result_data["link_count"] = len(links)
            
            # Extract images
            if extract_images:
                images = []
                for img in soup.find_all('img', src=True):
                    src = img['src']
                    # Convert relative URLs to absolute
                    if src.startswith('/'):
                        src = urljoin(url, src)
                    images.append({
                        "url": src,
                        "alt": img.get('alt', ''),
                        "title": img.get('title', '')
                    })
                result_data["images"] = images
                result_data["image_count"] = len(images)
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data=result_data,
                execution_time=execution_time,
                metadata={"operation": "scrape_webpage", "content_type": response.headers.get('content-type', '')}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to scrape webpage: {str(e)}",
                metadata={"url": url, "error_type": type(e).__name__}
            )
    
    def research_topic(self, topic: str, sources: List[str] = None, max_results_per_source: int = 5) -> ToolResult:
        """Conduct comprehensive research on a topic using multiple sources."""
        try:
            start_time = time.time()
            
            if sources is None:
                sources = ["duckduckgo", "wikipedia", "arxiv"]
            
            all_results = {}
            total_results = 0
            
            for source in sources:
                if source in self.search_engines:
                    search_result = self.web_search(topic, max_results_per_source, source)
                    if search_result.success:
                        all_results[source] = search_result.data["results"]
                        total_results += len(search_result.data["results"])
                    else:
                        all_results[source] = []
                        logger.warning(f"Failed to search {source}: {search_result.error}")
            
            # Generate research summary
            summary = self._generate_research_summary(topic, all_results)
            
            # Save research to file
            research_file = self.research_directory / f"{topic.replace(' ', '_')}_research.json"
            research_data = {
                "topic": topic,
                "timestamp": time.time(),
                "sources": sources,
                "results": all_results,
                "summary": summary,
                "total_results": total_results
            }
            
            with open(research_file, 'w') as f:
                json.dump(research_data, f, indent=2)
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "topic": topic,
                    "sources_used": sources,
                    "results_by_source": all_results,
                    "total_results": total_results,
                    "summary": summary,
                    "research_file": str(research_file.absolute())
                },
                execution_time=execution_time,
                metadata={"operation": "research_topic", "sources_count": len(sources)}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Research failed: {str(e)}",
                metadata={"topic": topic, "error_type": type(e).__name__}
            )
    
    def _generate_research_summary(self, topic: str, results: Dict[str, List[Dict[str, Any]]]) -> str:
        """Generate a summary of research results."""
        summary_parts = [f"Research Summary for: {topic}\n"]
        
        for source, source_results in results.items():
            if source_results:
                summary_parts.append(f"\n{source.upper()} Results ({len(source_results)} items):")
                for i, result in enumerate(source_results[:3], 1):  # Top 3 results
                    title = result.get("title", "No title")
                    snippet = result.get("snippet", "No description")[:200]
                    summary_parts.append(f"{i}. {title}")
                    summary_parts.append(f"   {snippet}...")
        
        return "\n".join(summary_parts)

class EnhancedMediaProcessor:
    """Enhanced media processing with comprehensive capabilities."""
    
    def __init__(self):
        self.media_directory = Path("media")
        self.media_directory.mkdir(exist_ok=True)
        self.processed_directory = Path("processed_media")
        self.processed_directory.mkdir(exist_ok=True)
    
    def process_image(self, image_path: str, operations: List[str], output_path: str = None) -> ToolResult:
        """Process an image with various operations."""
        try:
            start_time = time.time()
            
            if not PIL_AVAILABLE:
                return ToolResult(
                    success=False,
                    error="PIL not available for image processing",
                    metadata={"image_path": image_path}
                )
            
            image_path = Path(image_path)
            if not image_path.exists():
                return ToolResult(
                    success=False,
                    error=f"Image file not found: {image_path}",
                    metadata={"image_path": str(image_path)}
                )
            
            # Load image
            image = Image.open(image_path)
            original_size = image.size
            original_mode = image.mode
            
            # Apply operations
            applied_operations = []
            for operation in operations:
                if operation == "resize_50":
                    new_size = (image.width // 2, image.height // 2)
                    image = image.resize(new_size, Image.Resampling.LANCZOS)
                    applied_operations.append(f"resized to {new_size}")
                
                elif operation == "grayscale":
                    image = image.convert('L')
                    applied_operations.append("converted to grayscale")
                
                elif operation == "enhance_contrast":
                    enhancer = ImageEnhance.Contrast(image)
                    image = enhancer.enhance(1.5)
                    applied_operations.append("enhanced contrast")
                
                elif operation == "enhance_brightness":
                    enhancer = ImageEnhance.Brightness(image)
                    image = enhancer.enhance(1.2)
                    applied_operations.append("enhanced brightness")
                
                elif operation == "enhance_sharpness":
                    enhancer = ImageEnhance.Sharpness(image)
                    image = enhancer.enhance(1.5)
                    applied_operations.append("enhanced sharpness")
                
                elif operation == "blur":
                    image = image.filter(ImageFilter.BLUR)
                    applied_operations.append("applied blur")
                
                elif operation == "edge_enhance":
                    image = image.filter(ImageFilter.EDGE_ENHANCE)
                    applied_operations.append("enhanced edges")
                
                elif operation == "rotate_90":
                    image = image.rotate(90, expand=True)
                    applied_operations.append("rotated 90 degrees")
                
                elif operation == "flip_horizontal":
                    image = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                    applied_operations.append("flipped horizontally")
                
                elif operation == "flip_vertical":
                    image = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                    applied_operations.append("flipped vertically")
                
                else:
                    logger.warning(f"Unknown operation: {operation}")
            
            # Save processed image
            if output_path is None:
                output_path = self.processed_directory / f"processed_{image_path.name}"
            else:
                output_path = Path(output_path)
            
            output_path.parent.mkdir(parents=True, exist_ok=True)
            image.save(output_path)
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "input_path": str(image_path.absolute()),
                    "output_path": str(output_path.absolute()),
                    "original_size": original_size,
                    "final_size": image.size,
                    "original_mode": original_mode,
                    "final_mode": image.mode,
                    "operations_applied": applied_operations,
                    "file_size": output_path.stat().st_size if output_path.exists() else 0
                },
                execution_time=execution_time,
                metadata={"operation": "process_image", "operations_count": len(applied_operations)}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Image processing failed: {str(e)}",
                metadata={"image_path": image_path, "error_type": type(e).__name__}
            )
    
    def analyze_image(self, image_path: str) -> ToolResult:
        """Analyze an image and extract information."""
        try:
            start_time = time.time()
            
            if not PIL_AVAILABLE:
                return ToolResult(
                    success=False,
                    error="PIL not available for image analysis",
                    metadata={"image_path": image_path}
                )
            
            image_path = Path(image_path)
            if not image_path.exists():
                return ToolResult(
                    success=False,
                    error=f"Image file not found: {image_path}",
                    metadata={"image_path": str(image_path)}
                )
            
            # Load image
            image = Image.open(image_path)
            
            # Basic analysis
            analysis = {
                "filename": image_path.name,
                "format": image.format,
                "mode": image.mode,
                "size": image.size,
                "width": image.width,
                "height": image.height,
                "aspect_ratio": round(image.width / image.height, 2),
                "file_size": image_path.stat().st_size,
                "has_transparency": image.mode in ('RGBA', 'LA') or 'transparency' in image.info
            }
            
            # Color analysis
            if image.mode == 'RGB':
                # Get dominant colors
                colors = image.getcolors(maxcolors=256*256*256)
                if colors:
                    # Sort by frequency
                    colors.sort(key=lambda x: x[0], reverse=True)
                    dominant_colors = []
                    for count, color in colors[:5]:  # Top 5 colors
                        dominant_colors.append({
                            "color": color,
                            "count": count,
                            "percentage": round((count / (image.width * image.height)) * 100, 2)
                        })
                    analysis["dominant_colors"] = dominant_colors
            
            # Advanced analysis with OpenCV if available
            if OPENCV_AVAILABLE:
                # Convert PIL to OpenCV format
                cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
                
                # Calculate histogram
                hist_b = cv2.calcHist([cv_image], [0], None, [256], [0, 256])
                hist_g = cv2.calcHist([cv_image], [1], None, [256], [0, 256])
                hist_r = cv2.calcHist([cv_image], [2], None, [256], [0, 256])
                
                analysis["histogram_stats"] = {
                    "blue_mean": float(np.mean(hist_b)),
                    "green_mean": float(np.mean(hist_g)),
                    "red_mean": float(np.mean(hist_r))
                }
                
                # Edge detection
                gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
                edges = cv2.Canny(gray, 100, 200)
                edge_count = np.count_nonzero(edges)
                analysis["edge_density"] = round((edge_count / (image.width * image.height)) * 100, 2)
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data=analysis,
                execution_time=execution_time,
                metadata={"operation": "analyze_image", "opencv_available": OPENCV_AVAILABLE}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Image analysis failed: {str(e)}",
                metadata={"image_path": image_path, "error_type": type(e).__name__}
            )
    
    def create_thumbnail(self, image_path: str, size: Tuple[int, int] = (128, 128), output_path: str = None) -> ToolResult:
        """Create a thumbnail of an image."""
        try:
            start_time = time.time()
            
            if not PIL_AVAILABLE:
                return ToolResult(
                    success=False,
                    error="PIL not available for thumbnail creation",
                    metadata={"image_path": image_path}
                )
            
            image_path = Path(image_path)
            if not image_path.exists():
                return ToolResult(
                    success=False,
                    error=f"Image file not found: {image_path}",
                    metadata={"image_path": str(image_path)}
                )
            
            # Load and create thumbnail
            image = Image.open(image_path)
            original_size = image.size
            
            # Create thumbnail
            image.thumbnail(size, Image.Resampling.LANCZOS)
            
            # Save thumbnail
            if output_path is None:
                output_path = self.processed_directory / f"thumb_{image_path.name}"
            else:
                output_path = Path(output_path)
            
            output_path.parent.mkdir(parents=True, exist_ok=True)
            image.save(output_path)
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "input_path": str(image_path.absolute()),
                    "output_path": str(output_path.absolute()),
                    "original_size": original_size,
                    "thumbnail_size": image.size,
                    "requested_size": size,
                    "file_size": output_path.stat().st_size if output_path.exists() else 0
                },
                execution_time=execution_time,
                metadata={"operation": "create_thumbnail"}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Thumbnail creation failed: {str(e)}",
                metadata={"image_path": image_path, "error_type": type(e).__name__}
            )

class EnhancedFileManager:
    """Enhanced file management with comprehensive capabilities."""
    
    def __init__(self):
        self.temp_directory = Path(tempfile.gettempdir()) / "enhanced_agent"
        self.temp_directory.mkdir(exist_ok=True)
    
    def organize_files(self, directory: str, organize_by: str = "extension") -> ToolResult:
        """Organize files in a directory."""
        try:
            start_time = time.time()
            
            directory = Path(directory)
            if not directory.exists():
                return ToolResult(
                    success=False,
                    error=f"Directory not found: {directory}",
                    metadata={"directory": str(directory)}
                )
            
            if not directory.is_dir():
                return ToolResult(
                    success=False,
                    error=f"Path is not a directory: {directory}",
                    metadata={"directory": str(directory)}
                )
            
            organized_files = {}
            moved_files = []
            
            # Get all files in directory
            files = [f for f in directory.iterdir() if f.is_file()]
            
            for file_path in files:
                if organize_by == "extension":
                    # Organize by file extension
                    extension = file_path.suffix.lower() or "no_extension"
                    category = extension[1:] if extension.startswith('.') else extension
                elif organize_by == "type":
                    # Organize by file type
                    mime_type, _ = mimetypes.guess_type(str(file_path))
                    if mime_type:
                        category = mime_type.split('/')[0]  # image, text, video, etc.
                    else:
                        category = "unknown"
                elif organize_by == "size":
                    # Organize by file size
                    size = file_path.stat().st_size
                    if size < 1024:  # < 1KB
                        category = "tiny"
                    elif size < 1024 * 1024:  # < 1MB
                        category = "small"
                    elif size < 10 * 1024 * 1024:  # < 10MB
                        category = "medium"
                    else:
                        category = "large"
                else:
                    return ToolResult(
                        success=False,
                        error=f"Unknown organize_by option: {organize_by}",
                        metadata={"available_options": ["extension", "type", "size"]}
                    )
                
                # Create category directory
                category_dir = directory / category
                category_dir.mkdir(exist_ok=True)
                
                # Move file
                new_path = category_dir / file_path.name
                
                # Handle name conflicts
                counter = 1
                while new_path.exists():
                    name_parts = file_path.stem, counter, file_path.suffix
                    new_name = f"{name_parts[0]}_{name_parts[1]}{name_parts[2]}"
                    new_path = category_dir / new_name
                    counter += 1
                
                shutil.move(str(file_path), str(new_path))
                
                if category not in organized_files:
                    organized_files[category] = []
                organized_files[category].append(str(new_path))
                moved_files.append({
                    "original": str(file_path),
                    "new": str(new_path),
                    "category": category
                })
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "directory": str(directory.absolute()),
                    "organize_by": organize_by,
                    "organized_files": organized_files,
                    "moved_files": moved_files,
                    "categories_created": list(organized_files.keys()),
                    "total_files": len(moved_files)
                },
                execution_time=execution_time,
                metadata={"operation": "organize_files", "organize_by": organize_by}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"File organization failed: {str(e)}",
                metadata={"directory": directory, "error_type": type(e).__name__}
            )
    
    def find_duplicates(self, directory: str, method: str = "hash") -> ToolResult:
        """Find duplicate files in a directory."""
        try:
            start_time = time.time()
            
            directory = Path(directory)
            if not directory.exists():
                return ToolResult(
                    success=False,
                    error=f"Directory not found: {directory}",
                    metadata={"directory": str(directory)}
                )
            
            file_hashes = {}
            duplicates = {}
            total_files = 0
            
            # Walk through all files
            for file_path in directory.rglob('*'):
                if file_path.is_file():
                    total_files += 1
                    
                    if method == "hash":
                        # Use MD5 hash
                        hash_md5 = hashlib.md5()
                        with open(file_path, "rb") as f:
                            for chunk in iter(lambda: f.read(4096), b""):
                                hash_md5.update(chunk)
                        file_hash = hash_md5.hexdigest()
                    elif method == "size":
                        # Use file size
                        file_hash = str(file_path.stat().st_size)
                    elif method == "name":
                        # Use filename
                        file_hash = file_path.name
                    else:
                        return ToolResult(
                            success=False,
                            error=f"Unknown method: {method}",
                            metadata={"available_methods": ["hash", "size", "name"]}
                        )
                    
                    if file_hash in file_hashes:
                        # Duplicate found
                        if file_hash not in duplicates:
                            duplicates[file_hash] = [file_hashes[file_hash]]
                        duplicates[file_hash].append(str(file_path.absolute()))
                    else:
                        file_hashes[file_hash] = str(file_path.absolute())
            
            # Calculate statistics
            duplicate_groups = len(duplicates)
            duplicate_files = sum(len(group) for group in duplicates.values())
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "directory": str(directory.absolute()),
                    "method": method,
                    "total_files": total_files,
                    "duplicate_groups": duplicate_groups,
                    "duplicate_files": duplicate_files,
                    "duplicates": duplicates,
                    "space_wasted": self._calculate_wasted_space(duplicates)
                },
                execution_time=execution_time,
                metadata={"operation": "find_duplicates", "method": method}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Duplicate finding failed: {str(e)}",
                metadata={"directory": directory, "error_type": type(e).__name__}
            )
    
    def _calculate_wasted_space(self, duplicates: Dict[str, List[str]]) -> int:
        """Calculate space wasted by duplicate files."""
        wasted_space = 0
        for group in duplicates.values():
            if len(group) > 1:
                # Get size of first file
                try:
                    file_size = Path(group[0]).stat().st_size
                    # Wasted space is (number of duplicates - 1) * file size
                    wasted_space += (len(group) - 1) * file_size
                except:
                    continue
        return wasted_space
    
    def clean_directory(self, directory: str, operations: List[str]) -> ToolResult:
        """Clean a directory with various operations."""
        try:
            start_time = time.time()
            
            directory = Path(directory)
            if not directory.exists():
                return ToolResult(
                    success=False,
                    error=f"Directory not found: {directory}",
                    metadata={"directory": str(directory)}
                )
            
            cleaned_items = []
            space_freed = 0
            
            for operation in operations:
                if operation == "empty_files":
                    # Remove empty files
                    for file_path in directory.rglob('*'):
                        if file_path.is_file() and file_path.stat().st_size == 0:
                            file_path.unlink()
                            cleaned_items.append(f"Removed empty file: {file_path}")
                
                elif operation == "temp_files":
                    # Remove temporary files
                    temp_patterns = ['*.tmp', '*.temp', '*~', '*.bak', '*.swp']
                    for pattern in temp_patterns:
                        for file_path in directory.rglob(pattern):
                            if file_path.is_file():
                                size = file_path.stat().st_size
                                file_path.unlink()
                                space_freed += size
                                cleaned_items.append(f"Removed temp file: {file_path}")
                
                elif operation == "cache_files":
                    # Remove cache directories
                    cache_dirs = ['__pycache__', '.cache', 'node_modules/.cache']
                    for cache_dir in cache_dirs:
                        for dir_path in directory.rglob(cache_dir):
                            if dir_path.is_dir():
                                size = sum(f.stat().st_size for f in dir_path.rglob('*') if f.is_file())
                                shutil.rmtree(dir_path)
                                space_freed += size
                                cleaned_items.append(f"Removed cache dir: {dir_path}")
                
                elif operation == "old_logs":
                    # Remove old log files (older than 30 days)
                    import time
                    cutoff_time = time.time() - (30 * 24 * 60 * 60)  # 30 days ago
                    
                    for file_path in directory.rglob('*.log'):
                        if file_path.is_file() and file_path.stat().st_mtime < cutoff_time:
                            size = file_path.stat().st_size
                            file_path.unlink()
                            space_freed += size
                            cleaned_items.append(f"Removed old log: {file_path}")
                
                else:
                    logger.warning(f"Unknown cleaning operation: {operation}")
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "directory": str(directory.absolute()),
                    "operations": operations,
                    "cleaned_items": cleaned_items,
                    "items_removed": len(cleaned_items),
                    "space_freed": space_freed,
                    "space_freed_mb": round(space_freed / (1024 * 1024), 2)
                },
                execution_time=execution_time,
                metadata={"operation": "clean_directory", "operations_count": len(operations)}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Directory cleaning failed: {str(e)}",
                metadata={"directory": directory, "error_type": type(e).__name__}
            )
    
    def compress_files(self, files: List[str], output_path: str, compression_type: str = "zip") -> ToolResult:
        """Compress files into an archive."""
        try:
            start_time = time.time()
            
            if compression_type == "zip":
                import zipfile
                
                with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    for file_path in files:
                        file_path = Path(file_path)
                        if file_path.exists():
                            if file_path.is_file():
                                zipf.write(file_path, file_path.name)
                            elif file_path.is_dir():
                                for root, dirs, files_in_dir in os.walk(file_path):
                                    for file in files_in_dir:
                                        file_full_path = Path(root) / file
                                        arc_name = file_full_path.relative_to(file_path.parent)
                                        zipf.write(file_full_path, arc_name)
            
            elif compression_type == "tar":
                import tarfile
                
                with tarfile.open(output_path, 'w') as tarf:
                    for file_path in files:
                        file_path = Path(file_path)
                        if file_path.exists():
                            tarf.add(file_path, file_path.name)
            
            else:
                return ToolResult(
                    success=False,
                    error=f"Unknown compression type: {compression_type}",
                    metadata={"available_types": ["zip", "tar"]}
                )
            
            # Calculate compression ratio
            original_size = sum(Path(f).stat().st_size for f in files if Path(f).exists())
            compressed_size = Path(output_path).stat().st_size
            compression_ratio = round((1 - compressed_size / original_size) * 100, 2) if original_size > 0 else 0
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "files": files,
                    "output_path": output_path,
                    "compression_type": compression_type,
                    "original_size": original_size,
                    "compressed_size": compressed_size,
                    "compression_ratio": compression_ratio,
                    "files_compressed": len([f for f in files if Path(f).exists()])
                },
                execution_time=execution_time,
                metadata={"operation": "compress_files", "compression_type": compression_type}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"File compression failed: {str(e)}",
                metadata={"files": files, "error_type": type(e).__name__}
            )

# Global instances
research_engine = EnhancedResearchEngine()
media_processor = EnhancedMediaProcessor()
file_manager = EnhancedFileManager()

# Tool function wrappers for the registry
def web_search(query: str, num_results: int = 10, source: str = "duckduckgo", context: Dict[str, Any] = None) -> ToolResult:
    """Perform web search using various sources."""
    return research_engine.web_search(query, num_results, source)

def scrape_webpage(url: str, extract_text: bool = True, extract_links: bool = True, extract_images: bool = False, context: Dict[str, Any] = None) -> ToolResult:
    """Scrape content from a webpage."""
    return research_engine.scrape_webpage(url, extract_text, extract_links, extract_images)

def research_topic(topic: str, sources: List[str] = None, max_results_per_source: int = 5, context: Dict[str, Any] = None) -> ToolResult:
    """Conduct comprehensive research on a topic using multiple sources."""
    return research_engine.research_topic(topic, sources, max_results_per_source)

def process_image(image_path: str, operations: List[str], output_path: str = None, context: Dict[str, Any] = None) -> ToolResult:
    """Process an image with various operations."""
    return media_processor.process_image(image_path, operations, output_path)

def analyze_image(image_path: str, context: Dict[str, Any] = None) -> ToolResult:
    """Analyze an image and extract information."""
    return media_processor.analyze_image(image_path)

def create_thumbnail(image_path: str, size: Tuple[int, int] = (128, 128), output_path: str = None, context: Dict[str, Any] = None) -> ToolResult:
    """Create a thumbnail of an image."""
    return media_processor.create_thumbnail(image_path, size, output_path)

def organize_files(directory: str, organize_by: str = "extension", context: Dict[str, Any] = None) -> ToolResult:
    """Organize files in a directory."""
    return file_manager.organize_files(directory, organize_by)

def find_duplicates(directory: str, method: str = "hash", context: Dict[str, Any] = None) -> ToolResult:
    """Find duplicate files in a directory."""
    return file_manager.find_duplicates(directory, method)

def clean_directory(directory: str, operations: List[str], context: Dict[str, Any] = None) -> ToolResult:
    """Clean a directory with various operations."""
    return file_manager.clean_directory(directory, operations)

def compress_files(files: List[str], output_path: str, compression_type: str = "zip", context: Dict[str, Any] = None) -> ToolResult:
    """Compress files into an archive."""
    return file_manager.compress_files(files, output_path, compression_type)

# Enhanced tool definitions for registration
ENHANCED_TOOLS = [
    {
        "metadata": ToolMetadata(
            name="web_search",
            description="Perform web search using various sources (DuckDuckGo, Wikipedia, arXiv, GitHub)",
            category=ToolCategory.RESEARCH,
            input_schema={
                "query": "string",
                "num_results": "integer",
                "source": "string"
            },
            output_schema={
                "query": "string",
                "source": "string",
                "results": "array",
                "result_count": "integer"
            },
            required_params=["query"],
            optional_params=["num_results", "source", "context"],
            tags=["search", "research", "web", "information"],
            examples=[
                {
                    "input": {"query": "artificial intelligence", "source": "wikipedia"},
                    "output": {"query": "artificial intelligence", "result_count": 10}
                }
            ],
            security_level="safe"
        ),
        "function": web_search
    },
    {
        "metadata": ToolMetadata(
            name="scrape_webpage",
            description="Scrape content from a webpage including text, links, and images",
            category=ToolCategory.RESEARCH,
            input_schema={
                "url": "string",
                "extract_text": "boolean",
                "extract_links": "boolean",
                "extract_images": "boolean"
            },
            output_schema={
                "url": "string",
                "title": "string",
                "text": "string",
                "links": "array",
                "images": "array"
            },
            required_params=["url"],
            optional_params=["extract_text", "extract_links", "extract_images", "context"],
            tags=["scraping", "web", "content", "extraction"],
            examples=[
                {
                    "input": {"url": "https://example.com", "extract_text": True},
                    "output": {"url": "https://example.com", "title": "Example", "text_length": 1000}
                }
            ],
            security_level="moderate"
        ),
        "function": scrape_webpage
    },
    {
        "metadata": ToolMetadata(
            name="research_topic",
            description="Conduct comprehensive research on a topic using multiple sources",
            category=ToolCategory.RESEARCH,
            input_schema={
                "topic": "string",
                "sources": "array",
                "max_results_per_source": "integer"
            },
            output_schema={
                "topic": "string",
                "sources_used": "array",
                "results_by_source": "object",
                "total_results": "integer",
                "summary": "string"
            },
            required_params=["topic"],
            optional_params=["sources", "max_results_per_source", "context"],
            tags=["research", "comprehensive", "multi-source", "analysis"],
            examples=[
                {
                    "input": {"topic": "machine learning", "sources": ["wikipedia", "arxiv"]},
                    "output": {"topic": "machine learning", "total_results": 15}
                }
            ],
            security_level="safe"
        ),
        "function": research_topic
    },
    {
        "metadata": ToolMetadata(
            name="process_image",
            description="Process an image with various operations (resize, filters, enhancements)",
            category=ToolCategory.MEDIA_PROCESSING,
            input_schema={
                "image_path": "string",
                "operations": "array",
                "output_path": "string"
            },
            output_schema={
                "input_path": "string",
                "output_path": "string",
                "original_size": "array",
                "final_size": "array",
                "operations_applied": "array"
            },
            required_params=["image_path", "operations"],
            optional_params=["output_path", "context"],
            tags=["image", "processing", "filter", "enhancement"],
            examples=[
                {
                    "input": {"image_path": "photo.jpg", "operations": ["resize_50", "grayscale"]},
                    "output": {"operations_applied": ["resized to (400, 300)", "converted to grayscale"]}
                }
            ],
            security_level="safe"
        ),
        "function": process_image
    },
    {
        "metadata": ToolMetadata(
            name="analyze_image",
            description="Analyze an image and extract detailed information",
            category=ToolCategory.MEDIA_PROCESSING,
            input_schema={
                "image_path": "string"
            },
            output_schema={
                "filename": "string",
                "format": "string",
                "size": "array",
                "aspect_ratio": "number",
                "dominant_colors": "array",
                "edge_density": "number"
            },
            required_params=["image_path"],
            optional_params=["context"],
            tags=["image", "analysis", "metadata", "colors"],
            examples=[
                {
                    "input": {"image_path": "photo.jpg"},
                    "output": {"format": "JPEG", "size": [800, 600], "aspect_ratio": 1.33}
                }
            ],
            security_level="safe"
        ),
        "function": analyze_image
    },
    {
        "metadata": ToolMetadata(
            name="create_thumbnail",
            description="Create a thumbnail of an image",
            category=ToolCategory.MEDIA_PROCESSING,
            input_schema={
                "image_path": "string",
                "size": "array",
                "output_path": "string"
            },
            output_schema={
                "input_path": "string",
                "output_path": "string",
                "original_size": "array",
                "thumbnail_size": "array"
            },
            required_params=["image_path"],
            optional_params=["size", "output_path", "context"],
            tags=["image", "thumbnail", "resize", "preview"],
            examples=[
                {
                    "input": {"image_path": "photo.jpg", "size": [200, 200]},
                    "output": {"thumbnail_size": [200, 150]}
                }
            ],
            security_level="safe"
        ),
        "function": create_thumbnail
    },
    {
        "metadata": ToolMetadata(
            name="organize_files",
            description="Organize files in a directory by extension, type, or size",
            category=ToolCategory.FILE_MANAGEMENT,
            input_schema={
                "directory": "string",
                "organize_by": "string"
            },
            output_schema={
                "directory": "string",
                "organize_by": "string",
                "organized_files": "object",
                "categories_created": "array",
                "total_files": "integer"
            },
            required_params=["directory"],
            optional_params=["organize_by", "context"],
            tags=["files", "organize", "directory", "management"],
            examples=[
                {
                    "input": {"directory": "/path/to/files", "organize_by": "extension"},
                    "output": {"categories_created": ["jpg", "txt", "pdf"], "total_files": 25}
                }
            ],
            security_level="safe"
        ),
        "function": organize_files
    },
    {
        "metadata": ToolMetadata(
            name="find_duplicates",
            description="Find duplicate files in a directory using hash, size, or name comparison",
            category=ToolCategory.FILE_MANAGEMENT,
            input_schema={
                "directory": "string",
                "method": "string"
            },
            output_schema={
                "directory": "string",
                "method": "string",
                "total_files": "integer",
                "duplicate_groups": "integer",
                "duplicate_files": "integer",
                "space_wasted": "integer"
            },
            required_params=["directory"],
            optional_params=["method", "context"],
            tags=["files", "duplicates", "cleanup", "space"],
            examples=[
                {
                    "input": {"directory": "/path/to/files", "method": "hash"},
                    "output": {"duplicate_groups": 5, "duplicate_files": 12, "space_wasted": 1048576}
                }
            ],
            security_level="safe"
        ),
        "function": find_duplicates
    },
    {
        "metadata": ToolMetadata(
            name="clean_directory",
            description="Clean a directory by removing empty files, temp files, cache, and old logs",
            category=ToolCategory.FILE_MANAGEMENT,
            input_schema={
                "directory": "string",
                "operations": "array"
            },
            output_schema={
                "directory": "string",
                "operations": "array",
                "items_removed": "integer",
                "space_freed": "integer",
                "space_freed_mb": "number"
            },
            required_params=["directory", "operations"],
            optional_params=["context"],
            tags=["files", "cleanup", "maintenance", "space"],
            examples=[
                {
                    "input": {"directory": "/path/to/clean", "operations": ["temp_files", "empty_files"]},
                    "output": {"items_removed": 15, "space_freed_mb": 25.6}
                }
            ],
            security_level="moderate"
        ),
        "function": clean_directory
    },
    {
        "metadata": ToolMetadata(
            name="compress_files",
            description="Compress files into a ZIP or TAR archive",
            category=ToolCategory.FILE_MANAGEMENT,
            input_schema={
                "files": "array",
                "output_path": "string",
                "compression_type": "string"
            },
            output_schema={
                "files": "array",
                "output_path": "string",
                "compression_type": "string",
                "original_size": "integer",
                "compressed_size": "integer",
                "compression_ratio": "number"
            },
            required_params=["files", "output_path"],
            optional_params=["compression_type", "context"],
            tags=["files", "compression", "archive", "zip"],
            examples=[
                {
                    "input": {"files": ["file1.txt", "file2.jpg"], "output_path": "archive.zip"},
                    "output": {"compression_ratio": 65.2, "files_compressed": 2}
                }
            ],
            security_level="safe"
        ),
        "function": compress_files
    }
]

