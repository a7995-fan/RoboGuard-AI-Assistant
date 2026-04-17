"""
总结服务类：用户提问，搜索参考资料，将提问和参考资料提交给模型，让模型总结回复
"""
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from src.rag.vector_store import VectorStoreService
from src.utils.prompt_loader import load_rag_prompts
from langchain_core.prompts import PromptTemplate
from src.model.factory import chat_model
from src.utils.logger_handler import logger
import time
from functools import lru_cache


def print_prompt(prompt):
    """
    打印提示词
    
    Args:
        prompt: 提示词
        
    Returns:
        提示词
    """
    print("="*20)
    print(prompt.to_string())
    print("="*20)
    return prompt


class RagSummarizeService(object):
    _instance = None
    _initialized = False
    
    def __new__(cls):
        """
        单例模式，确保只创建一个RagSummarizeService实例
        """
        if cls._instance is None:
            cls._instance = super(RagSummarizeService, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """
        初始化RAG总结服务
        """
        if not RagSummarizeService._initialized:
            try:
                start_time = time.time()
                self.vector_store = VectorStoreService()
                self.retriever = self.vector_store.get_retriever()
                self.prompt_text = load_rag_prompts()
                self.prompt_template = PromptTemplate.from_template(self.prompt_text)
                self.model = chat_model
                self.chain = self._init_chain()
                logger.info(f"初始化RagSummarizeService耗时: {time.time() - start_time:.2f}秒")
                RagSummarizeService._initialized = True
            except Exception as e:
                logger.error(f"初始化RagSummarizeService失败: {str(e)}")
                raise

    def _init_chain(self):
        """
        初始化链
        
        Returns:
            链对象
        """
        try:
            # 移除print_prompt，提高生产环境性能
            chain = self.prompt_template | self.model | StrOutputParser()
            return chain
        except Exception as e:
            logger.error(f"初始化链失败: {str(e)}")
            raise

    @lru_cache(maxsize=100)
    def retriever_docs(self, query: str) -> list[Document]:
        """
        检索文档
        
        Args:
            query: 查询语句
            
        Returns:
            文档列表
        """
        try:
            start_time = time.time()
            # 使用带缓存的检索方法
            result = self.vector_store.retrieve_cached(query)
            logger.info(f"检索文档耗时: {time.time() - start_time:.2f}秒，返回 {len(result)} 个结果")
            return result
        except Exception as e:
            logger.error(f"检索文档失败: {str(e)}")
            return []

    @lru_cache(maxsize=100)
    def rag_summarize(self, query: str) -> str:
        """
        RAG总结
        
        Args:
            query: 查询语句
            
        Returns:
            总结结果
        """
        try:
            start_time = time.time()
            context_docs = self.retriever_docs(query)

            # 优化上下文构建
            context = ""
            counter = 0
            max_docs = 5  # 限制最大文档数，提高性能
            for doc in context_docs[:max_docs]:
                counter += 1
                # 限制每个文档的长度，避免上下文过长
                content = doc.page_content[:500]  # 限制每个文档的长度
                context += f"【参考资料{counter}】: {content} | 来源: {doc.metadata.get('source', '未知')}\n"

            # 执行总结
            result = self.chain.invoke(
                {
                    "input": query,
                    "context": context,
                }
            )
            
            logger.info(f"RAG总结耗时: {time.time() - start_time:.2f}秒")
            return result
        except Exception as e:
            logger.error(f"RAG总结失败: {str(e)}")
            return f"生成总结时发生错误: {str(e)}"


if __name__ == '__main__':
    rag = RagSummarizeService()
    start_time = time.time()
    result = rag.rag_summarize("小户型适合哪些扫地机器人")
    print(f"总耗时: {time.time() - start_time:.2f}秒")
    print(result)
