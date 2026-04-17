import os
import hashlib
from src.utils.logger_handler import logger
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader


def get_file_md5_hex(filepath: str):     # 获取文件的md5的十六进制字符串
    """
    获取文件的MD5值
    
    Args:
        filepath: 文件路径
        
    Returns:
        MD5十六进制字符串
    """

    if not os.path.exists(filepath):
        logger.error(f"[md5计算]文件{filepath}不存在")
        return None

    if not os.path.isfile(filepath):
        logger.error(f"[md5计算]路径{filepath}不是文件")
        return None

    md5_obj = hashlib.md5()

    chunk_size = 4096       # 4KB分片，避免文件过大爆内存
    try:
        with open(filepath, "rb") as f:     # 必须二进制读取
            while chunk := f.read(chunk_size):
                md5_obj.update(chunk)

            md5_hex = md5_obj.hexdigest()
            return md5_hex
    except Exception as e:
        logger.error(f"计算文件{filepath}md5失败，{str(e)}")
        return None


def listdir_with_allowed_type(path: str, allowed_types: tuple[str]):        # 返回文件夹内的文件列表（允许的文件后缀）
    """
    获取指定类型的文件列表
    
    Args:
        path: 文件夹路径
        allowed_types: 允许的文件类型
        
    Returns:
        文件路径列表
    """
    files = []

    if not os.path.isdir(path):
        logger.error(f"[listdir_with_allowed_type]{path}不是文件夹")
        return files

    try:
        for f in os.listdir(path):
            if f.endswith(allowed_types):
                files.append(os.path.join(path, f))

        return files
    except Exception as e:
        logger.error(f"获取文件列表失败: {str(e)}")
        return files


def pdf_loader(filepath: str, passwd=None) -> list[Document]:
    """
    加载PDF文件
    
    Args:
        filepath: 文件路径
        passwd: 密码
        
    Returns:
        文档列表
    """
    try:
        return PyPDFLoader(filepath, passwd).load()
    except Exception as e:
        logger.error(f"加载PDF文件失败: {str(e)}")
        return []


def txt_loader(filepath: str) -> list[Document]:
    """
    加载TXT文件
    
    Args:
        filepath: 文件路径
        
    Returns:
        文档列表
    """
    try:
        return TextLoader(filepath, encoding="utf-8").load()
    except Exception as e:
        logger.error(f"加载TXT文件失败: {str(e)}")
        return []
