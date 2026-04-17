import os
import unittest
from src.utils.path_tool import get_project_root, get_abs_path


class TestPathTool(unittest.TestCase):
    """
    测试路径工具
    """
    
    def test_get_project_root(self):
        """
        测试获取项目根目录
        """
        root = get_project_root()
        self.assertTrue(os.path.isdir(root))
        # 检查根目录是否包含config文件夹
        self.assertTrue(os.path.isdir(os.path.join(root, "config")))
    
    def test_get_abs_path(self):
        """
        测试获取绝对路径
        """
        relative_path = "config/rag.yml"
        abs_path = get_abs_path(relative_path)
        self.assertTrue(os.path.isabs(abs_path))
        self.assertTrue(abs_path.endswith(relative_path))


if __name__ == '__main__':
    unittest.main()
