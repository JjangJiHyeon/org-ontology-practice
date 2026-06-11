import os
import sys
import json
import unittest
from rdflib import Graph, Namespace, RDF, Literal

# 상위 폴더 경로 추가하여 scripts 모듈 임포트 가능케 함
test_dir = os.path.dirname(os.path.abspath(__file__))
project_dir = os.path.dirname(test_dir)
if project_dir not in sys.path:
    sys.path.append(project_dir)

from scripts.reasoning_utils import materialize_reasoning

class TestW2SPARQLQueries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ttl_path = os.path.join(project_dir, 'ontology', 'org-2026.ttl')
        cls.expected_path = os.path.join(project_dir, 'harness', 'w2-expected-results.json')
        cls.queries_dir = os.path.join(project_dir, 'queries', 'w2')
        
        # 1. TTL 파일 파싱 및 로드
        cls.g = Graph()
        cls.g.parse(cls.ttl_path, format="turtle")
        cls.inf_g = materialize_reasoning(cls.g)
        
        # 2. expected JSON 로드
        with open(cls.expected_path, 'r', encoding='utf-8') as f:
            cls.expected_data = json.load(f)

    def test_ttl_parse(self):
        """W2: org-2026.ttl 파일이 정상적으로 파싱되는지 검증"""
        g_test = Graph()
        try:
            g_test.parse(self.ttl_path, format="turtle")
            parsed = True
        except Exception as e:
            parsed = False
        self.assertTrue(parsed, "TTL file parsing should succeed")

    def test_query_files_exist(self):
        """W2: queries/w2/*.rq 8개 파일이 모두 존재하는지 검증"""
        for i in range(1, 9):
            cq_id = f"cq{i}"
            matched = [f for f in os.listdir(self.queries_dir) if f.startswith(cq_id + "_") and f.endswith(".rq")]
            self.assertEqual(len(matched), 1, f"Should have exactly 1 query file for {cq_id}")

    def test_cq_queries_match_expected(self):
        """W2: 각 SPARQL 쿼리 실행 결과가 expected JSON 명세와 일치하는지 개별 검증"""
        for cq in self.expected_data["cqs"]:
            cq_id = cq["cq_id"]
            expected_results = cq["expected"]
            
            # 쿼리 파일 찾기 및 읽기
            matched_files = [f for f in os.listdir(self.queries_dir) if f.startswith(cq_id + "_") and f.endswith(".rq")]
            self.assertEqual(len(matched_files), 1, f"Query file for {cq_id} is missing")
            query_file = os.path.join(self.queries_dir, matched_files[0])
            with open(query_file, 'r', encoding='utf-8') as qf:
                query_str = qf.read()
                
            # 질의 실행 (추론 그래프 대상)
            qres = self.inf_g.query(query_str)
            
            # 결과 정형화
            actual_results = []
            for row in qres:
                row_dict = {}
                for var in qres.vars:
                    val = row[var]
                    if val is not None:
                        if isinstance(val, Literal) and val.datatype in [None, RDF.langString, Literal(1).datatype]:
                            try:
                                row_dict[str(var)] = int(val)
                            except ValueError:
                                row_dict[str(var)] = str(val)
                        else:
                            row_dict[str(var)] = str(val)
                actual_results.append(row_dict)
                
            # 검증 1: 개수 일치
            self.assertEqual(len(actual_results), len(expected_results), 
                             f"Row count mismatch for {cq_id}. Expected {len(expected_results)}, got {len(actual_results)}")
            
            # 검증 2: Set 기반 값 매칭 (기대 결과 행이 실제 결과에 포함되어 있는지)
            for exp in expected_results:
                found_match = False
                for act in actual_results:
                    key_match = True
                    for k, v in exp.items():
                        val_act = str(act.get(k, "")).strip() if isinstance(act.get(k), str) else act.get(k)
                        val_exp = str(v).strip() if isinstance(v, str) else v
                        if val_act != val_exp:
                            key_match = False
                            break
                    if key_match:
                        found_match = True
                        break
                self.assertTrue(found_match, f"Expected row {exp} not found in actual results for {cq_id}")

if __name__ == '__main__':
    unittest.main()
