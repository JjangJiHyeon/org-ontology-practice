import os
import unittest
from rdflib import Graph

class TestTTLParse(unittest.TestCase):
    def test_ttl_parsing(self):
        # 파일 경로 설정
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_dir = os.path.dirname(test_dir)
        ttl_path = os.path.join(project_dir, 'ontology', 'org-2026.ttl')
        
        self.assertTrue(os.path.exists(ttl_path), f"TTL file not found at {ttl_path}")
        
        # 파싱 수행
        g = Graph()
        try:
            g.parse(ttl_path, format="turtle")
            parsed = True
        except Exception as e:
            parsed = False
            self.fail(f"Failed to parse TTL file: {e}")
            
        self.assertTrue(parsed, "TTL parsing should succeed")

if __name__ == '__main__':
    unittest.main()
