"""
Enhanced File Operations Tools
Provides comprehensive file system management, format conversion, and cloud storage integration.
"""

import os
import shutil
import json
import csv
import time
import hashlib
import mimetypes
import zipfile
import tarfile
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Union, Tuple
import tempfile
import subprocess

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    logging.warning("Pandas not available. Advanced data file operations will be limited.")

try:
    from PIL import Image, ImageOps
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logging.warning("PIL not available. Image operations will be limited.")

try:
    import PyPDF2
    import pdfplumber
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    logging.warning("PDF libraries not available. PDF operations will be limited.")

try:
    import docx
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    logging.warning("python-docx not available. Word document operations will be limited.")

from enhanced_agent_core import ToolMetadata, ToolResult, ToolCategory

logger = logging.getLogger(__name__)

class EnhancedFileOperations:
    """Enhanced file operations with comprehensive format support and intelligent features."""
    
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp(prefix="enhanced_agent_")
        self.supported_formats = {
            'text': ['.txt', '.md', '.rst', '.log', '.csv', '.json', '.xml', '.yaml', '.yml'],
            'image': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp', '.svg'],
            'document': ['.pdf', '.docx', '.doc', '.odt', '.rtf'],
            'archive': ['.zip', '.tar', '.tar.gz', '.tar.bz2', '.rar'],
            'data': ['.csv', '.json', '.xlsx', '.xls', '.parquet'],
            'code': ['.py', '.js', '.html', '.css', '.cpp', '.java', '.go', '.rs']
        }
        
    def create_directory(self, directory_path: str, parents: bool = True, exist_ok: bool = True) -> ToolResult:
        """Create directory with enhanced options."""
        try:
            start_time = time.time()
            path = Path(directory_path)
            
            if path.exists() and not exist_ok:
                return ToolResult(
                    success=False,
                    error=f"Directory already exists: {directory_path}",
                    metadata={"path": str(path), "exists": True}
                )
            
            path.mkdir(parents=parents, exist_ok=exist_ok)
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "directory_path": str(path.absolute()),
                    "created": not path.existed_before if hasattr(path, 'existed_before') else True,
                    "parents_created": parents,
                    "permissions": oct(path.stat().st_mode)[-3:] if path.exists() else None
                },
                execution_time=execution_time,
                metadata={"operation": "create_directory", "path_type": "directory"}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to create directory: {str(e)}",
                metadata={"directory_path": directory_path, "error_type": type(e).__name__}
            )
    
    def list_directory(self, directory_path: str = ".", pattern: str = "*", recursive: bool = False, 
                      include_hidden: bool = False, detailed: bool = False) -> ToolResult:
        """Enhanced directory listing with filtering and detailed information."""
        try:
            start_time = time.time()
            path = Path(directory_path)
            
            if not path.exists():
                return ToolResult(
                    success=False,
                    error=f"Directory does not exist: {directory_path}",
                    metadata={"path": str(path)}
                )
            
            if not path.is_dir():
                return ToolResult(
                    success=False,
                    error=f"Path is not a directory: {directory_path}",
                    metadata={"path": str(path), "is_file": path.is_file()}
                )
            
            # Get file list
            if recursive:
                files = list(path.rglob(pattern))
            else:
                files = list(path.glob(pattern))
            
            # Filter hidden files if requested
            if not include_hidden:
                files = [f for f in files if not f.name.startswith('.')]
            
            # Prepare file information
            file_list = []
            total_size = 0
            file_count = 0
            dir_count = 0
            
            for file_path in sorted(files):
                try:
                    stat = file_path.stat()
                    is_dir = file_path.is_dir()
                    
                    if is_dir:
                        dir_count += 1
                    else:
                        file_count += 1
                        total_size += stat.st_size
                    
                    file_info = {
                        "name": file_path.name,
                        "path": str(file_path.absolute()),
                        "relative_path": str(file_path.relative_to(path)),
                        "is_directory": is_dir,
                        "size": stat.st_size if not is_dir else None,
                        "modified": stat.st_mtime
                    }
                    
                    if detailed:
                        file_info.update({
                            "permissions": oct(stat.st_mode)[-3:],
                            "owner": stat.st_uid,
                            "group": stat.st_gid,
                            "created": stat.st_ctime,
                            "accessed": stat.st_atime,
                            "mime_type": mimetypes.guess_type(str(file_path))[0] if not is_dir else None,
                            "extension": file_path.suffix.lower() if not is_dir else None
                        })
                    
                    file_list.append(file_info)
                    
                except (OSError, PermissionError) as e:
                    logger.warning(f"Could not access {file_path}: {e}")
                    continue
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "directory": str(path.absolute()),
                    "files": file_list,
                    "summary": {
                        "total_items": len(file_list),
                        "file_count": file_count,
                        "directory_count": dir_count,
                        "total_size": total_size,
                        "pattern": pattern,
                        "recursive": recursive
                    }
                },
                execution_time=execution_time,
                metadata={"operation": "list_directory", "item_count": len(file_list)}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to list directory: {str(e)}",
                metadata={"directory_path": directory_path, "error_type": type(e).__name__}
            )
    
    def read_file(self, file_path: str, encoding: str = "utf-8", max_size: int = 10*1024*1024) -> ToolResult:
        """Enhanced file reading with format detection and size limits."""
        try:
            start_time = time.time()
            path = Path(file_path)
            
            if not path.exists():
                return ToolResult(
                    success=False,
                    error=f"File does not exist: {file_path}",
                    metadata={"path": str(path)}
                )
            
            if not path.is_file():
                return ToolResult(
                    success=False,
                    error=f"Path is not a file: {file_path}",
                    metadata={"path": str(path), "is_directory": path.is_dir()}
                )
            
            # Check file size
            file_size = path.stat().st_size
            if file_size > max_size:
                return ToolResult(
                    success=False,
                    error=f"File too large: {file_size} bytes (max: {max_size})",
                    metadata={"file_size": file_size, "max_size": max_size}
                )
            
            # Detect file type and read accordingly
            file_extension = path.suffix.lower()
            mime_type = mimetypes.guess_type(str(path))[0]
            
            content_data = {
                "file_path": str(path.absolute()),
                "file_name": path.name,
                "file_size": file_size,
                "mime_type": mime_type,
                "extension": file_extension,
                "encoding": encoding
            }
            
            # Handle different file types
            if file_extension in ['.json']:
                with open(path, 'r', encoding=encoding) as f:
                    content = json.load(f)
                content_data["content"] = content
                content_data["content_type"] = "json"
                
            elif file_extension in ['.csv'] and PANDAS_AVAILABLE:
                df = pd.read_csv(path)
                content_data["content"] = df.to_dict('records')
                content_data["content_type"] = "csv"
                content_data["rows"] = len(df)
                content_data["columns"] = list(df.columns)
                
            elif file_extension in ['.xlsx', '.xls'] and PANDAS_AVAILABLE:
                df = pd.read_excel(path)
                content_data["content"] = df.to_dict('records')
                content_data["content_type"] = "excel"
                content_data["rows"] = len(df)
                content_data["columns"] = list(df.columns)
                
            elif file_extension == '.pdf' and PDF_AVAILABLE:
                text_content = ""
                with pdfplumber.open(path) as pdf:
                    for page in pdf.pages:
                        text_content += page.extract_text() or ""
                content_data["content"] = text_content
                content_data["content_type"] = "pdf_text"
                content_data["page_count"] = len(pdf.pages)
                
            elif file_extension in ['.docx'] and DOCX_AVAILABLE:
                doc = Document(path)
                text_content = "\n".join([paragraph.text for paragraph in doc.paragraphs])
                content_data["content"] = text_content
                content_data["content_type"] = "docx_text"
                content_data["paragraph_count"] = len(doc.paragraphs)
                
            else:
                # Default text reading
                try:
                    with open(path, 'r', encoding=encoding) as f:
                        content = f.read()
                    content_data["content"] = content
                    content_data["content_type"] = "text"
                    content_data["line_count"] = content.count('\n') + 1
                    content_data["word_count"] = len(content.split())
                    content_data["char_count"] = len(content)
                except UnicodeDecodeError:
                    # Try binary reading for non-text files
                    with open(path, 'rb') as f:
                        binary_content = f.read()
                    content_data["content"] = binary_content.hex()
                    content_data["content_type"] = "binary"
                    content_data["binary_size"] = len(binary_content)
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data=content_data,
                execution_time=execution_time,
                metadata={"operation": "read_file", "file_type": content_data["content_type"]}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to read file: {str(e)}",
                metadata={"file_path": file_path, "error_type": type(e).__name__}
            )
    
    def write_file(self, file_path: str, content: Union[str, bytes, Dict, List], 
                   encoding: str = "utf-8", backup: bool = False, create_dirs: bool = True) -> ToolResult:
        """Enhanced file writing with backup and format handling."""
        try:
            start_time = time.time()
            path = Path(file_path)
            
            # Create parent directories if needed
            if create_dirs and not path.parent.exists():
                path.parent.mkdir(parents=True, exist_ok=True)
            
            # Create backup if file exists and backup is requested
            backup_path = None
            if backup and path.exists():
                backup_path = path.with_suffix(path.suffix + '.backup')
                shutil.copy2(path, backup_path)
            
            # Determine write mode and content based on type
            file_extension = path.suffix.lower()
            
            if isinstance(content, (dict, list)) and file_extension == '.json':
                with open(path, 'w', encoding=encoding) as f:
                    json.dump(content, f, indent=2, ensure_ascii=False)
                content_type = "json"
                
            elif isinstance(content, list) and file_extension == '.csv':
                if PANDAS_AVAILABLE and content and isinstance(content[0], dict):
                    df = pd.DataFrame(content)
                    df.to_csv(path, index=False, encoding=encoding)
                    content_type = "csv_from_dict"
                else:
                    with open(path, 'w', encoding=encoding, newline='') as f:
                        if content and isinstance(content[0], (list, tuple)):
                            writer = csv.writer(f)
                            writer.writerows(content)
                            content_type = "csv_from_list"
                        else:
                            f.write(str(content))
                            content_type = "text"
                            
            elif isinstance(content, bytes):
                with open(path, 'wb') as f:
                    f.write(content)
                content_type = "binary"
                
            else:
                # Default text writing
                with open(path, 'w', encoding=encoding) as f:
                    f.write(str(content))
                content_type = "text"
            
            # Get file info after writing
            file_size = path.stat().st_size
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "file_path": str(path.absolute()),
                    "file_name": path.name,
                    "file_size": file_size,
                    "content_type": content_type,
                    "encoding": encoding if content_type != "binary" else None,
                    "backup_created": backup_path is not None,
                    "backup_path": str(backup_path) if backup_path else None,
                    "directories_created": create_dirs and not path.parent.existed_before if hasattr(path.parent, 'existed_before') else False
                },
                execution_time=execution_time,
                metadata={"operation": "write_file", "content_type": content_type}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to write file: {str(e)}",
                metadata={"file_path": file_path, "error_type": type(e).__name__}
            )
    
    def copy_file(self, source_path: str, destination_path: str, overwrite: bool = False, 
                  preserve_metadata: bool = True) -> ToolResult:
        """Enhanced file copying with metadata preservation and conflict handling."""
        try:
            start_time = time.time()
            source = Path(source_path)
            destination = Path(destination_path)
            
            if not source.exists():
                return ToolResult(
                    success=False,
                    error=f"Source file does not exist: {source_path}",
                    metadata={"source": str(source)}
                )
            
            if destination.exists() and not overwrite:
                return ToolResult(
                    success=False,
                    error=f"Destination file exists and overwrite is False: {destination_path}",
                    metadata={"destination": str(destination), "overwrite": overwrite}
                )
            
            # Create destination directory if needed
            destination.parent.mkdir(parents=True, exist_ok=True)
            
            # Perform copy operation
            if preserve_metadata:
                shutil.copy2(source, destination)
            else:
                shutil.copy(source, destination)
            
            # Get file information
            source_size = source.stat().st_size
            dest_size = destination.stat().st_size
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "source_path": str(source.absolute()),
                    "destination_path": str(destination.absolute()),
                    "file_size": dest_size,
                    "preserve_metadata": preserve_metadata,
                    "overwrite": overwrite,
                    "copy_successful": source_size == dest_size
                },
                execution_time=execution_time,
                metadata={"operation": "copy_file", "size_match": source_size == dest_size}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to copy file: {str(e)}",
                metadata={"source_path": source_path, "destination_path": destination_path, "error_type": type(e).__name__}
            )
    
    def move_file(self, source_path: str, destination_path: str, overwrite: bool = False) -> ToolResult:
        """Enhanced file moving with conflict handling."""
        try:
            start_time = time.time()
            source = Path(source_path)
            destination = Path(destination_path)
            
            if not source.exists():
                return ToolResult(
                    success=False,
                    error=f"Source file does not exist: {source_path}",
                    metadata={"source": str(source)}
                )
            
            if destination.exists() and not overwrite:
                return ToolResult(
                    success=False,
                    error=f"Destination file exists and overwrite is False: {destination_path}",
                    metadata={"destination": str(destination), "overwrite": overwrite}
                )
            
            # Create destination directory if needed
            destination.parent.mkdir(parents=True, exist_ok=True)
            
            # Get source info before moving
            source_size = source.stat().st_size
            
            # Perform move operation
            shutil.move(str(source), str(destination))
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "source_path": source_path,
                    "destination_path": str(destination.absolute()),
                    "file_size": source_size,
                    "overwrite": overwrite,
                    "move_successful": destination.exists() and not source.exists()
                },
                execution_time=execution_time,
                metadata={"operation": "move_file", "completed": True}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to move file: {str(e)}",
                metadata={"source_path": source_path, "destination_path": destination_path, "error_type": type(e).__name__}
            )
    
    def delete_file(self, file_path: str, force: bool = False, to_trash: bool = False) -> ToolResult:
        """Enhanced file deletion with safety options."""
        try:
            start_time = time.time()
            path = Path(file_path)
            
            if not path.exists():
                return ToolResult(
                    success=False,
                    error=f"File does not exist: {file_path}",
                    metadata={"path": str(path)}
                )
            
            # Get file info before deletion
            is_directory = path.is_dir()
            file_size = path.stat().st_size if not is_directory else None
            
            # Safety check for important files
            if not force and path.name.startswith('.') and path.name in ['.env', '.git', '.gitignore']:
                return ToolResult(
                    success=False,
                    error=f"Refusing to delete important file without force flag: {file_path}",
                    metadata={"path": str(path), "force": force, "important_file": True}
                )
            
            # Move to trash if requested (simple implementation)
            if to_trash:
                trash_dir = Path.home() / '.trash'
                trash_dir.mkdir(exist_ok=True)
                trash_path = trash_dir / f"{path.name}_{int(time.time())}"
                shutil.move(str(path), str(trash_path))
                deleted_path = str(trash_path)
            else:
                # Direct deletion
                if is_directory:
                    shutil.rmtree(path)
                else:
                    path.unlink()
                deleted_path = str(path)
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "deleted_path": file_path,
                    "was_directory": is_directory,
                    "file_size": file_size,
                    "to_trash": to_trash,
                    "trash_location": deleted_path if to_trash else None,
                    "force": force
                },
                execution_time=execution_time,
                metadata={"operation": "delete_file", "method": "trash" if to_trash else "permanent"}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to delete file: {str(e)}",
                metadata={"file_path": file_path, "error_type": type(e).__name__}
            )
    
    def get_file_info(self, file_path: str, include_hash: bool = False) -> ToolResult:
        """Get comprehensive file information."""
        try:
            start_time = time.time()
            path = Path(file_path)
            
            if not path.exists():
                return ToolResult(
                    success=False,
                    error=f"File does not exist: {file_path}",
                    metadata={"path": str(path)}
                )
            
            stat = path.stat()
            is_directory = path.is_dir()
            
            file_info = {
                "path": str(path.absolute()),
                "name": path.name,
                "parent": str(path.parent),
                "is_directory": is_directory,
                "is_file": path.is_file(),
                "is_symlink": path.is_symlink(),
                "size": stat.st_size,
                "created": stat.st_ctime,
                "modified": stat.st_mtime,
                "accessed": stat.st_atime,
                "permissions": oct(stat.st_mode)[-3:],
                "owner": stat.st_uid,
                "group": stat.st_gid
            }
            
            if not is_directory:
                file_info.update({
                    "extension": path.suffix.lower(),
                    "stem": path.stem,
                    "mime_type": mimetypes.guess_type(str(path))[0],
                    "file_type": self._classify_file_type(path.suffix.lower())
                })
                
                # Calculate hash if requested
                if include_hash:
                    hash_md5 = hashlib.md5()
                    with open(path, "rb") as f:
                        for chunk in iter(lambda: f.read(4096), b""):
                            hash_md5.update(chunk)
                    file_info["md5_hash"] = hash_md5.hexdigest()
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data=file_info,
                execution_time=execution_time,
                metadata={"operation": "get_file_info", "hash_calculated": include_hash}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to get file info: {str(e)}",
                metadata={"file_path": file_path, "error_type": type(e).__name__}
            )
    
    def create_archive(self, source_paths: List[str], archive_path: str, 
                      archive_type: str = "zip", compression_level: int = 6) -> ToolResult:
        """Create archive from multiple files/directories."""
        try:
            start_time = time.time()
            archive_path_obj = Path(archive_path)
            
            # Create parent directory if needed
            archive_path_obj.parent.mkdir(parents=True, exist_ok=True)
            
            files_added = []
            total_size = 0
            
            if archive_type.lower() == "zip":
                with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=compression_level) as zipf:
                    for source_path in source_paths:
                        source = Path(source_path)
                        if source.exists():
                            if source.is_file():
                                zipf.write(source, source.name)
                                files_added.append(str(source))
                                total_size += source.stat().st_size
                            elif source.is_dir():
                                for file_path in source.rglob('*'):
                                    if file_path.is_file():
                                        arcname = str(file_path.relative_to(source.parent))
                                        zipf.write(file_path, arcname)
                                        files_added.append(str(file_path))
                                        total_size += file_path.stat().st_size
            
            elif archive_type.lower() in ["tar", "tar.gz", "tar.bz2"]:
                mode = "w"
                if archive_type.lower() == "tar.gz":
                    mode = "w:gz"
                elif archive_type.lower() == "tar.bz2":
                    mode = "w:bz2"
                
                with tarfile.open(archive_path, mode) as tarf:
                    for source_path in source_paths:
                        source = Path(source_path)
                        if source.exists():
                            tarf.add(source, arcname=source.name)
                            if source.is_file():
                                files_added.append(str(source))
                                total_size += source.stat().st_size
                            else:
                                for file_path in source.rglob('*'):
                                    if file_path.is_file():
                                        files_added.append(str(file_path))
                                        total_size += file_path.stat().st_size
            
            else:
                return ToolResult(
                    success=False,
                    error=f"Unsupported archive type: {archive_type}",
                    metadata={"supported_types": ["zip", "tar", "tar.gz", "tar.bz2"]}
                )
            
            # Get archive info
            archive_size = archive_path_obj.stat().st_size
            compression_ratio = (total_size - archive_size) / total_size if total_size > 0 else 0
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "archive_path": str(archive_path_obj.absolute()),
                    "archive_type": archive_type,
                    "files_added": files_added,
                    "file_count": len(files_added),
                    "original_size": total_size,
                    "archive_size": archive_size,
                    "compression_ratio": compression_ratio,
                    "compression_level": compression_level
                },
                execution_time=execution_time,
                metadata={"operation": "create_archive", "compression_achieved": compression_ratio > 0}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to create archive: {str(e)}",
                metadata={"archive_path": archive_path, "archive_type": archive_type, "error_type": type(e).__name__}
            )
    
    def extract_archive(self, archive_path: str, extract_to: str = None, 
                       password: str = None) -> ToolResult:
        """Extract archive with password support."""
        try:
            start_time = time.time()
            archive_path_obj = Path(archive_path)
            
            if not archive_path_obj.exists():
                return ToolResult(
                    success=False,
                    error=f"Archive does not exist: {archive_path}",
                    metadata={"path": str(archive_path_obj)}
                )
            
            # Determine extract location
            if extract_to is None:
                extract_to = archive_path_obj.parent / archive_path_obj.stem
            
            extract_path = Path(extract_to)
            extract_path.mkdir(parents=True, exist_ok=True)
            
            extracted_files = []
            archive_type = None
            
            # Detect and extract based on file extension
            if archive_path_obj.suffix.lower() == '.zip':
                archive_type = "zip"
                with zipfile.ZipFile(archive_path, 'r') as zipf:
                    if password:
                        zipf.setpassword(password.encode())
                    zipf.extractall(extract_path)
                    extracted_files = zipf.namelist()
            
            elif archive_path_obj.suffix.lower() in ['.tar', '.gz', '.bz2'] or '.tar.' in archive_path_obj.name:
                archive_type = "tar"
                with tarfile.open(archive_path, 'r:*') as tarf:
                    tarf.extractall(extract_path)
                    extracted_files = tarf.getnames()
            
            else:
                return ToolResult(
                    success=False,
                    error=f"Unsupported archive format: {archive_path_obj.suffix}",
                    metadata={"file_extension": archive_path_obj.suffix}
                )
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "archive_path": str(archive_path_obj.absolute()),
                    "extract_path": str(extract_path.absolute()),
                    "archive_type": archive_type,
                    "extracted_files": extracted_files,
                    "file_count": len(extracted_files),
                    "password_used": password is not None
                },
                execution_time=execution_time,
                metadata={"operation": "extract_archive", "files_extracted": len(extracted_files)}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to extract archive: {str(e)}",
                metadata={"archive_path": archive_path, "error_type": type(e).__name__}
            )
    
    def _classify_file_type(self, extension: str) -> str:
        """Classify file type based on extension."""
        for file_type, extensions in self.supported_formats.items():
            if extension in extensions:
                return file_type
        return "unknown"
    
    def cleanup_temp_files(self) -> ToolResult:
        """Clean up temporary files created by the agent."""
        try:
            start_time = time.time()
            
            if os.path.exists(self.temp_dir):
                shutil.rmtree(self.temp_dir)
                self.temp_dir = tempfile.mkdtemp(prefix="enhanced_agent_")
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "temp_dir": self.temp_dir,
                    "cleanup_completed": True
                },
                execution_time=execution_time,
                metadata={"operation": "cleanup_temp_files"}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to cleanup temp files: {str(e)}",
                metadata={"error_type": type(e).__name__}
            )

# Global file operations instance
file_operations = EnhancedFileOperations()

# Tool function wrappers for the registry
def create_directory(directory_path: str, parents: bool = True, exist_ok: bool = True, context: Dict[str, Any] = None) -> ToolResult:
    """Create a directory with enhanced options."""
    return file_operations.create_directory(directory_path, parents, exist_ok)

def list_directory(directory_path: str = ".", pattern: str = "*", recursive: bool = False, 
                  include_hidden: bool = False, detailed: bool = False, context: Dict[str, Any] = None) -> ToolResult:
    """List directory contents with filtering options."""
    return file_operations.list_directory(directory_path, pattern, recursive, include_hidden, detailed)

def read_file(file_path: str, encoding: str = "utf-8", max_size: int = 10*1024*1024, context: Dict[str, Any] = None) -> ToolResult:
    """Read file with format detection."""
    return file_operations.read_file(file_path, encoding, max_size)

def write_file(file_path: str, content: Union[str, bytes, Dict, List], encoding: str = "utf-8", 
               backup: bool = False, create_dirs: bool = True, context: Dict[str, Any] = None) -> ToolResult:
    """Write file with format handling."""
    return file_operations.write_file(file_path, content, encoding, backup, create_dirs)

def copy_file(source_path: str, destination_path: str, overwrite: bool = False, 
              preserve_metadata: bool = True, context: Dict[str, Any] = None) -> ToolResult:
    """Copy file with metadata preservation."""
    return file_operations.copy_file(source_path, destination_path, overwrite, preserve_metadata)

def move_file(source_path: str, destination_path: str, overwrite: bool = False, context: Dict[str, Any] = None) -> ToolResult:
    """Move file with conflict handling."""
    return file_operations.move_file(source_path, destination_path, overwrite)

def delete_file(file_path: str, force: bool = False, to_trash: bool = False, context: Dict[str, Any] = None) -> ToolResult:
    """Delete file with safety options."""
    return file_operations.delete_file(file_path, force, to_trash)

def get_file_info(file_path: str, include_hash: bool = False, context: Dict[str, Any] = None) -> ToolResult:
    """Get comprehensive file information."""
    return file_operations.get_file_info(file_path, include_hash)

def create_archive(source_paths: List[str], archive_path: str, archive_type: str = "zip", 
                  compression_level: int = 6, context: Dict[str, Any] = None) -> ToolResult:
    """Create archive from files/directories."""
    return file_operations.create_archive(source_paths, archive_path, archive_type, compression_level)

def extract_archive(archive_path: str, extract_to: str = None, password: str = None, context: Dict[str, Any] = None) -> ToolResult:
    """Extract archive with password support."""
    return file_operations.extract_archive(archive_path, extract_to, password)

# Enhanced tool definitions for registration
ENHANCED_TOOLS = [
    {
        "metadata": ToolMetadata(
            name="create_directory",
            description="Create directory with enhanced options and parent creation",
            category=ToolCategory.FILE_OPERATIONS,
            input_schema={
                "directory_path": "string",
                "parents": "boolean",
                "exist_ok": "boolean"
            },
            output_schema={
                "directory_path": "string",
                "created": "boolean",
                "permissions": "string"
            },
            required_params=["directory_path"],
            optional_params=["parents", "exist_ok", "context"],
            tags=["directory", "create", "filesystem"],
            examples=[
                {
                    "input": {"directory_path": "projects/my_project"},
                    "output": {"directory_path": "/path/to/projects/my_project", "created": True}
                }
            ],
            security_level="safe"
        ),
        "function": create_directory
    },
    {
        "metadata": ToolMetadata(
            name="list_directory",
            description="List directory contents with advanced filtering and detailed information",
            category=ToolCategory.FILE_OPERATIONS,
            input_schema={
                "directory_path": "string",
                "pattern": "string",
                "recursive": "boolean",
                "include_hidden": "boolean",
                "detailed": "boolean"
            },
            output_schema={
                "directory": "string",
                "files": "array",
                "summary": "object"
            },
            required_params=[],
            optional_params=["directory_path", "pattern", "recursive", "include_hidden", "detailed", "context"],
            tags=["directory", "list", "files", "filesystem"],
            examples=[
                {
                    "input": {"directory_path": ".", "detailed": True},
                    "output": {"directory": "/current/path", "files": [], "summary": {}}
                }
            ],
            security_level="safe"
        ),
        "function": list_directory
    },
    {
        "metadata": ToolMetadata(
            name="read_file",
            description="Read file with intelligent format detection and size limits",
            category=ToolCategory.FILE_OPERATIONS,
            input_schema={
                "file_path": "string",
                "encoding": "string",
                "max_size": "integer"
            },
            output_schema={
                "file_path": "string",
                "content": "any",
                "content_type": "string",
                "file_size": "integer"
            },
            required_params=["file_path"],
            optional_params=["encoding", "max_size", "context"],
            tags=["file", "read", "content", "format"],
            examples=[
                {
                    "input": {"file_path": "data.json"},
                    "output": {"file_path": "/path/to/data.json", "content": {}, "content_type": "json"}
                }
            ],
            security_level="safe"
        ),
        "function": read_file
    },
    {
        "metadata": ToolMetadata(
            name="write_file",
            description="Write file with format handling and backup options",
            category=ToolCategory.FILE_OPERATIONS,
            input_schema={
                "file_path": "string",
                "content": "any",
                "encoding": "string",
                "backup": "boolean",
                "create_dirs": "boolean"
            },
            output_schema={
                "file_path": "string",
                "file_size": "integer",
                "content_type": "string",
                "backup_created": "boolean"
            },
            required_params=["file_path", "content"],
            optional_params=["encoding", "backup", "create_dirs", "context"],
            tags=["file", "write", "create", "backup"],
            examples=[
                {
                    "input": {"file_path": "output.txt", "content": "Hello World"},
                    "output": {"file_path": "/path/to/output.txt", "file_size": 11, "content_type": "text"}
                }
            ],
            security_level="moderate"
        ),
        "function": write_file
    },
    {
        "metadata": ToolMetadata(
            name="copy_file",
            description="Copy file with metadata preservation and conflict handling",
            category=ToolCategory.FILE_OPERATIONS,
            input_schema={
                "source_path": "string",
                "destination_path": "string",
                "overwrite": "boolean",
                "preserve_metadata": "boolean"
            },
            output_schema={
                "source_path": "string",
                "destination_path": "string",
                "file_size": "integer",
                "copy_successful": "boolean"
            },
            required_params=["source_path", "destination_path"],
            optional_params=["overwrite", "preserve_metadata", "context"],
            tags=["file", "copy", "duplicate"],
            examples=[
                {
                    "input": {"source_path": "file.txt", "destination_path": "backup/file.txt"},
                    "output": {"source_path": "/path/to/file.txt", "destination_path": "/path/to/backup/file.txt"}
                }
            ],
            security_level="safe"
        ),
        "function": copy_file
    },
    {
        "metadata": ToolMetadata(
            name="move_file",
            description="Move file with conflict handling",
            category=ToolCategory.FILE_OPERATIONS,
            input_schema={
                "source_path": "string",
                "destination_path": "string",
                "overwrite": "boolean"
            },
            output_schema={
                "source_path": "string",
                "destination_path": "string",
                "file_size": "integer",
                "move_successful": "boolean"
            },
            required_params=["source_path", "destination_path"],
            optional_params=["overwrite", "context"],
            tags=["file", "move", "relocate"],
            examples=[
                {
                    "input": {"source_path": "temp.txt", "destination_path": "archive/temp.txt"},
                    "output": {"source_path": "temp.txt", "destination_path": "/path/to/archive/temp.txt"}
                }
            ],
            security_level="moderate"
        ),
        "function": move_file
    },
    {
        "metadata": ToolMetadata(
            name="delete_file",
            description="Delete file with safety options and trash support",
            category=ToolCategory.FILE_OPERATIONS,
            input_schema={
                "file_path": "string",
                "force": "boolean",
                "to_trash": "boolean"
            },
            output_schema={
                "deleted_path": "string",
                "was_directory": "boolean",
                "file_size": "integer",
                "trash_location": "string"
            },
            required_params=["file_path"],
            optional_params=["force", "to_trash", "context"],
            tags=["file", "delete", "remove", "trash"],
            examples=[
                {
                    "input": {"file_path": "old_file.txt", "to_trash": True},
                    "output": {"deleted_path": "old_file.txt", "was_directory": False, "trash_location": "/home/.trash/old_file.txt_123456"}
                }
            ],
            security_level="high_risk"
        ),
        "function": delete_file
    },
    {
        "metadata": ToolMetadata(
            name="get_file_info",
            description="Get comprehensive file information including metadata and optional hash",
            category=ToolCategory.FILE_OPERATIONS,
            input_schema={
                "file_path": "string",
                "include_hash": "boolean"
            },
            output_schema={
                "path": "string",
                "name": "string",
                "size": "integer",
                "created": "number",
                "modified": "number",
                "permissions": "string",
                "mime_type": "string",
                "md5_hash": "string"
            },
            required_params=["file_path"],
            optional_params=["include_hash", "context"],
            tags=["file", "info", "metadata", "hash"],
            examples=[
                {
                    "input": {"file_path": "document.pdf", "include_hash": True},
                    "output": {"path": "/path/to/document.pdf", "size": 1024, "mime_type": "application/pdf"}
                }
            ],
            security_level="safe"
        ),
        "function": get_file_info
    },
    {
        "metadata": ToolMetadata(
            name="create_archive",
            description="Create compressed archive from multiple files and directories",
            category=ToolCategory.FILE_OPERATIONS,
            input_schema={
                "source_paths": "array",
                "archive_path": "string",
                "archive_type": "string",
                "compression_level": "integer"
            },
            output_schema={
                "archive_path": "string",
                "archive_type": "string",
                "file_count": "integer",
                "original_size": "integer",
                "archive_size": "integer",
                "compression_ratio": "number"
            },
            required_params=["source_paths", "archive_path"],
            optional_params=["archive_type", "compression_level", "context"],
            tags=["archive", "compress", "zip", "tar"],
            examples=[
                {
                    "input": {"source_paths": ["file1.txt", "file2.txt"], "archive_path": "backup.zip"},
                    "output": {"archive_path": "/path/to/backup.zip", "file_count": 2, "compression_ratio": 0.3}
                }
            ],
            security_level="safe"
        ),
        "function": create_archive
    },
    {
        "metadata": ToolMetadata(
            name="extract_archive",
            description="Extract compressed archive with password support",
            category=ToolCategory.FILE_OPERATIONS,
            input_schema={
                "archive_path": "string",
                "extract_to": "string",
                "password": "string"
            },
            output_schema={
                "archive_path": "string",
                "extract_path": "string",
                "archive_type": "string",
                "extracted_files": "array",
                "file_count": "integer"
            },
            required_params=["archive_path"],
            optional_params=["extract_to", "password", "context"],
            tags=["archive", "extract", "unzip", "untar"],
            examples=[
                {
                    "input": {"archive_path": "backup.zip", "extract_to": "extracted/"},
                    "output": {"archive_path": "/path/to/backup.zip", "file_count": 5, "archive_type": "zip"}
                }
            ],
            security_level="moderate"
        ),
        "function": extract_archive
    }
]

