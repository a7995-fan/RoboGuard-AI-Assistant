import os
import unittest
from src.utils.file_handler import get_file_md5_hex, listdir_with_allowed_type, pdf_loader, txt_loader
from src.utils.path_tool import get_abs_path


class TestFileHandler(unittest.TestCase):
    """
    测试文件处理工具
    """
    
    def test_get_file_md5_hex(self):
        """
        测试获取文件MD5值
        """
        # 测试存在的文件
        test_file = get_abs_path("config/rag.yml")
        md5 = get_file_md5_hex(test_file)
        self.assertIsInstance(md5, str)
        self.assertEqual(len(md5), 32)  # MD5值应该是32个字符
        
        # 测试不存在的文件
        non_existent_file = get_abs_path("non_existent_file.txt")
        md5 = get_file_md5_hex(non_existent_file)
        self.assertIsNone(md5)
        
        # 测试目录
        test_dir = get_abs_path("config")
        md5 = get_file_md5_hex(test_dir)
        self.assertIsNone(md5)
    
    def test_listdir_with_allowed_type(self):
        """
        测试获取指定类型的文件列表
        """
        # 测试config目录中的yml文件
        config_dir = get_abs_path("config")
        yml_files = listdir_with_allowed_type(config_dir, (".yml",))
        self.assertIsInstance(yml_files, list)
        self.assertTrue(len(yml_files) > 0)
        for file in yml_files:
            self.assertTrue(file.endswith(".yml"))
        
        # 测试不存在的目录
        non_existent_dir = get_abs_path("non_existent_dir")
        files = listdir_with_allowed_type(non_existent_dir, (".txt",))
        self.assertEqual(files, [])
    
    def test_txt_loader(self):
        """
        测试加载TXT文件
        """
        # 测试存在的TXT文件
        test_file = get_abs_path("data/扫地机器人100问2.txt")
        if os.path.exists(test_file):
            documents = txt_loader(test_file)
            self.assertIsInstance(documents, list)
            self.assertTrue(len(documents) > 0)
    
    def test_pdf_loader(self):
        """
        测试加载PDF文件
        """
        try:
            import pypdf
        except ImportError:
            self.skipTest("pypdf package not installed")
        
        # 测试存在的PDF文件
        test_file = get_abs_path("data/扫地机器人100问.pdf")
        if os.path.exists(test_file):
            documents = pdf_loader(test_file)
            self.assertIsInstance(documents, list)
            self.assertTrue(len(documents) > 0)


if __name__ == '__main__':
    unittest.main()
