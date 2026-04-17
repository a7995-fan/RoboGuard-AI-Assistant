from langchain_chroma import Chroma
from langchain_core.documents import Document
from src.utils.config_handler import chroma_conf
from src.model.factory import embed_model
from langchain_text_splitters import RecursiveCharacterTextSplitter
from src.utils.path_tool import get_abs_path
from src.utils.file_handler import pdf_loader, txt_loader, listdir_with_allowed_type, get_file_md5_hex
from src.utils.logger_handler import logger
import os
import time
from functools import lru_cache


class VectorStoreService:
    _instance = None
    _initialized = False
    
    def __new__(cls):
        """
        单例模式，确保只创建一个VectorStoreService实例
        """
        if cls._instance is None:
            cls._instance = super(VectorStoreService, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """
        初始化向量存储服务
        """
        if not VectorStoreService._initialized:
            try:
                start_time = time.time()
                self.vector_store = Chroma(
                    collection_name=chroma_conf["collection_name"],
                    embedding_function=embed_model,
                    persist_directory=chroma_conf["persist_directory"],
                )
                logger.info(f"初始化Chroma向量存储耗时: {time.time() - start_time:.2f}秒")

                self.spliter = RecursiveCharacterTextSplitter(
                    chunk_size=chroma_conf["chunk_size"],
                    chunk_overlap=chroma_conf["chunk_overlap"],
                    separators=chroma_conf["separators"],
                    length_function=len,
                )
                
                # 初始化文档缓存
                self._document_cache = {}
                
                VectorStoreService._initialized = True
            except Exception as e:
                logger.error(f"初始化VectorStoreService失败: {str(e)}")
                raise

    def get_retriever(self):
        """
        获取检索器
        
        Returns:
            检索器对象
        """
        try:
            # 配置检索参数
            search_kwargs = {
                "k": chroma_conf["k"],
                "score_threshold": chroma_conf.get("score_threshold", 0.5)  # 添加分数阈值
            }
            return self.vector_store.as_retriever(search_kwargs=search_kwargs)
        except Exception as e:
            logger.error(f"获取检索器失败: {str(e)}")
            raise

    @lru_cache(maxsize=100)
    def retrieve_cached(self, query: str):
        """
        带缓存的检索方法
        
        Args:
            query: 查询语句
            
        Returns:
            文档列表
        """
        try:
            retriever = self.get_retriever()
            return retriever.invoke(query)
        except Exception as e:
            logger.error(f"缓存检索失败: {str(e)}")
            return []

    def load_document(self):
        """
        从数据文件夹内读取数据文件，转为向量存入向量库
        要计算文件的MD5做去重
        """

        def check_md5_hex(md5_for_check: str):
            """
            检查MD5是否已经处理过
            
            Args:
                md5_for_check: MD5值
                
            Returns:
                是否已经处理过
            """
            try:
                md5_file_path = get_abs_path(chroma_conf["md5_hex_store"])
                if not os.path.exists(md5_file_path):
                    # 创建文件
                    with open(md5_file_path, "w", encoding="utf-8") as f:
                        f.close()
                    return False            # md5 没处理过

                with open(md5_file_path, "r", encoding="utf-8") as f:
                    for line in f.readlines():
                        line = line.strip()
                        if line == md5_for_check:
                            return True     # md5 处理过

                return False            # md5 没处理过
            except Exception as e:
                logger.error(f"检查MD5失败: {str(e)}")
                return False

        def save_md5_hex(md5_for_check: str):
            """
            保存MD5值
            
            Args:
                md5_for_check: MD5值
            """
            try:
                md5_file_path = get_abs_path(chroma_conf["md5_hex_store"])
                with open(md5_file_path, "a", encoding="utf-8") as f:
                    f.write(md5_for_check + "\n")
            except Exception as e:
                logger.error(f"保存MD5失败: {str(e)}")

        def get_file_documents(read_path: str):
            """
            获取文件文档
            
            Args:
                read_path: 文件路径
                
            Returns:
                文档列表
            """
            try:
                # 检查缓存
                if read_path in self._document_cache:
                    return self._document_cache[read_path]
                
                if read_path.endswith("txt"):
                    documents = txt_loader(read_path)
                elif read_path.endswith("pdf"):
                    documents = pdf_loader(read_path)
                else:
                    documents = []
                
                # 缓存结果
                self._document_cache[read_path] = documents
                return documents
            except Exception as e:
                logger.error(f"获取文件文档失败: {str(e)}")
                return []

        try:
            start_time = time.time()
            allowed_files_path: list[str] = listdir_with_allowed_type(
                get_abs_path(chroma_conf["data_path"]),
                tuple(chroma_conf["allow_knowledge_file_type"]),
            )
            logger.info(f"找到 {len(allowed_files_path)} 个文件需要处理")

            processed_count = 0
            for path in allowed_files_path:
                # 获取文件的MD5
                md5_hex = get_file_md5_hex(path)

                if not md5_hex:
                    logger.warning(f"[加载知识库]{path}计算MD5失败，跳过")
                    continue

                if check_md5_hex(md5_hex):
                    logger.info(f"[加载知识库]{path}内容已经存在知识库内，跳过")
                    continue

                try:
                    file_start_time = time.time()
                    documents: list[Document] = get_file_documents(path)

                    if not documents:
                        logger.warning(f"[加载知识库]{path}内没有有效文本内容，跳过")
                        continue

                    # 优化分块策略
                    split_document: list[Document] = self.spliter.split_documents(documents)

                    if not split_document:
                        logger.warning(f"[加载知识库]{path}分片后没有有效文本内容，跳过")
                        continue

                    # 批量添加文档，提高性能
                    batch_size = chroma_conf.get("batch_size", 100)
                    for i in range(0, len(split_document), batch_size):
                        batch = split_document[i:i+batch_size]
                        self.vector_store.add_documents(batch)

                    # 记录这个已经处理好的文件的md5，避免下次重复加载
                    save_md5_hex(md5_hex)
                    processed_count += 1

                    logger.info(f"[加载知识库]{path} 内容加载成功，耗时: {time.time() - file_start_time:.2f}秒")
                except Exception as e:
                    # exc_info为True会记录详细的报错堆栈，如果为False仅记录报错信息本身
                    logger.error(f"[加载知识库]{path}加载失败：{str(e)}", exc_info=True)
                    continue
            
            logger.info(f"文档加载完成，处理了 {processed_count} 个文件，总耗时: {time.time() - start_time:.2f}秒")
        except Exception as e:
            logger.error(f"加载文档失败: {str(e)}")


if __name__ == '__main__':
    vs = VectorStoreService()
    vs.load_document()
    retriever = vs.get_retriever()
    
    # 测试检索性能
    start_time = time.time()
    res = retriever.invoke("迷路")
    logger.info(f"检索耗时: {time.time() - start_time:.2f}秒，返回 {len(res)} 个结果")
    
    for r in res:
        print(r.page_content)
        print("-"*20)
