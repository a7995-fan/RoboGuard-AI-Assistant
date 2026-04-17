from abc import ABC, abstractmethod
from typing import Optional
from langchain_core.embeddings import Embeddings
from langchain_community.chat_models.tongyi import BaseChatModel
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_community.chat_models.tongyi import ChatTongyi
from src.utils.config_handler import rag_conf
from src.utils.logger_handler import logger


class BaseModelFactory(ABC):
    """
    基础模型工厂抽象类
    """
    @abstractmethod
    def generator(self) -> Optional[Embeddings | BaseChatModel]:
        """
        生成模型
        
        Returns:
            模型实例
        """
        pass


class ChatModelFactory(BaseModelFactory):
    """
    聊天模型工厂
    """
    def generator(self) -> Optional[Embeddings | BaseChatModel]:
        """
        生成聊天模型
        
        Returns:
            聊天模型实例
        """
        try:
            return ChatTongyi(model=rag_conf["chat_model_name"])
        except Exception as e:
            logger.error(f"创建聊天模型失败: {str(e)}")
            return None


class EmbeddingsFactory(BaseModelFactory):
    """
    嵌入模型工厂
    """
    def generator(self) -> Optional[Embeddings | BaseChatModel]:
        """
        生成嵌入模型
        
        Returns:
            嵌入模型实例
        """
        try:
            return DashScopeEmbeddings(model=rag_conf["embedding_model_name"])
        except Exception as e:
            logger.error(f"创建嵌入模型失败: {str(e)}")
            return None


# 全局模型实例
chat_model = ChatModelFactory().generator()
embed_model = EmbeddingsFactory().generator()

# 验证模型初始化
if not chat_model:
    logger.error("聊天模型初始化失败")

if not embed_model:
    logger.error("嵌入模型初始化失败")
