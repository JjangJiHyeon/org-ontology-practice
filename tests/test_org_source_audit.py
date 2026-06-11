import os
import json
import glob
import unittest
from scripts.audit_org_against_source import run_audit

class TestOrgSourceAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_dir = os.path.dirname(os.path.abspath(__file__))
        cls.project_dir = os.path.dirname(test_dir)
        cls.sot_path = os.path.join(cls.project_dir, 'harness', 'org-source-of-truth.json')

    def test_sot_file_exists(self):
        """harness/org-source-of-truth.json 파일 실존 여부 확인"""
        self.assertTrue(os.path.exists(self.sot_path), "Source of Truth json file is missing.")

    def test_audit_logic_passes(self):
        """audit_org_against_source.py의 run_audit 함수 가동 시 True 반환 검증"""
        # run_audit inside scripts/audit_org_against_source.py
        success = run_audit()
        self.assertTrue(success, "Organization SOT Audit failed.")

    def test_absent_labels_not_in_deliverables(self):
        """required_absent_labels 오인식 오타 리스트가 실제 지정 산출물 파일에 부존재하는지 테스트"""
        with open(self.sot_path, "r", encoding="utf-8") as f:
            sot = json.load(f)
            
        absent_labels = sot.get("required_absent_labels", [])
        
        # Scan patterns
        scan_patterns = [
            os.path.join(self.project_dir, "ontology", "org-2026.ttl"),
            os.path.join(self.project_dir, "ontology", "org-2026.owl"),
            os.path.join(self.project_dir, "data", "*.json"),
            os.path.join(self.project_dir, "neo4j", "w3_seed.cypher"),
            os.path.join(self.project_dir, "harness", "*expected-results*.json")
        ]
        
        scan_files = []
        for pattern in scan_patterns:
            scan_files.extend(glob.glob(pattern))
            
        for file_path in scan_files:
            # Skip checking SOT file itself
            if "org-source-of-truth.json" in file_path:
                continue
                
            with open(file_path, "r", encoding="utf-8") as sf:
                content = sf.read()
                
            for label in absent_labels:
                self.assertNotIn(
                    label, 
                    content, 
                    f"Typo label '{label}' detected inside target deliverable: {file_path}"
                )

if __name__ == '__main__':
    unittest.main()
