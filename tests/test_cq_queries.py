import os
import sys
import unittest
from rdflib import Graph, Namespace, URIRef, RDF, Literal

# 상위 폴더 경로 추가하여 scripts 모듈 임포트 가능케 함
test_dir = os.path.dirname(os.path.abspath(__file__))
project_dir = os.path.dirname(test_dir)
if project_dir not in sys.path:
    sys.path.append(project_dir)

from scripts.run_w1_checks import materialize_reasoning, CQ_QUERIES

class TestCQQueries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ttl_path = os.path.join(project_dir, 'ontology', 'org-2026.ttl')
        cls.g = Graph()
        cls.g.parse(cls.ttl_path, format="turtle")
        cls.inf_g = materialize_reasoning(cls.g)
        cls.PINS = Namespace("http://example.org/pins#")

    def test_explicit_has_leader(self):
        """[명시 테스트] 온톨로지본부의 책임자가 차상민으로 명시되어 있는지 검증"""
        ontology_hq = self.PINS.OntologyHQ
        has_leader = self.PINS.hasLeader
        cha_sang_min = self.PINS.ChaSangMin
        
        # 원본 그래프(명시 트리플)에 직접 존재해야 함
        self.assertIn((ontology_hq, has_leader, cha_sang_min), self.g, 
                      "Explicit triple (OntologyHQ hasLeader ChaSangMin) should exist in original graph")

    def test_inferred_leads(self):
        """[추론 테스트] 역관계(InverseOf) 추론에 의해 차상민이 온톨로지본부를 이끈다는 사실이 도출되는지 검증"""
        ontology_hq = self.PINS.OntologyHQ
        leads = self.PINS.leads
        cha_sang_min = self.PINS.ChaSangMin
        
        # 원본 그래프에는 존재하지 않아야 함
        self.assertNotIn((cha_sang_min, leads, ontology_hq), self.g, 
                         "leads relation should NOT exist in original graph before reasoning")
        
        # 추론(materialized) 그래프에는 반드시 존재해야 함
        self.assertIn((cha_sang_min, leads, ontology_hq), self.inf_g, 
                      "leads relation (ChaSangMin leads OntologyHQ) should be inferred after reasoning")

    def test_inferred_subproperty(self):
        """[추론 테스트] 하위 속성(subPropertyOf) 추론에 의해 AX1본부장 한정훈이 AX1본부의 member로 도출되는지 검증"""
        ax1_hq = self.PINS.AX1HQ
        has_member = self.PINS.hasMember
        han_jung_hoon = self.PINS.HanJungHoon
        
        # 원본 그래프에는 hasLeader만 존재하고 hasMember는 없어야 함
        self.assertNotIn((ax1_hq, has_member, han_jung_hoon), self.g, 
                         "hasMember relation should NOT exist in original graph for AX1 leader before reasoning")
        
        # 추론 그래프에는 hasLeader -> hasMember로 유도되어 존재해야 함
        self.assertIn((ax1_hq, has_member, han_jung_hoon), self.inf_g, 
                      "hasMember relation (AX1HQ hasMember HanJungHoon) should be inferred after reasoning")

    def test_inferred_transitive_sub_unit(self):
        """[추론 테스트] 전이적 속성(TransitiveProperty) 추론에 의해 AI_CoE가 파인트리의 하위 조직으로 도출되는지 검증"""
        ai_coe = self.PINS.AICoE
        sub_unit_of = self.PINS.subUnitOf
        pine_tree = self.PINS.PineTree
        
        # 원본 그래프에는 직접 subUnitOf가 설정되어 있지 않음 (AICoE -> AICoEHQ -> PineTree 계층)
        self.assertNotIn((ai_coe, sub_unit_of, pine_tree), self.g, 
                         "Transitive subUnitOf relation should NOT exist directly in original graph")
        
        # 추론 그래프에는 전이 추론(AICoE -> AICoEHQ, AICoEHQ -> PineTree => AICoE -> PineTree)이 적용되어 있어야 함
        self.assertIn((ai_coe, sub_unit_of, pine_tree), self.inf_g, 
                      "Transitive relation (AICoE subUnitOf PineTree) should be inferred after reasoning")

    def test_cq1_explicit_yoo_ji_hyeon(self):
        """CQ1: 유지현이 AI_CoE 조직에 속해 있는지 질의 검증"""
        qres = self.g.query(CQ_QUERIES["cq1"])
        results = [row for row in qres]
        self.assertEqual(len(results), 1, "There should be exactly one matching record for YooJiHyeon membership")
        row = results[0]
        self.assertEqual(str(row.person_id), "YooJiHyeon")
        self.assertEqual(str(row.organization_id), "AICoE")

    def test_cq8_transitive_path(self):
        """CQ8: 유지현의 상위 조직 경로를 추론 그래프 상에서 조회했을 때 AICoEHQ와 PineTree가 모두 도출되는지 검증"""
        # 원본 그래프에서는 directOrg의 상위 조직인 AICoEHQ만 잡힘
        qres_g = self.g.query(CQ_QUERIES["cq8"])
        parents_g = {str(row.organization_id) for row in qres_g}
        self.assertIn("AICoEHQ", parents_g)
        self.assertNotIn("PineTree", parents_g, "PineTree should not be directly linked in original graph")
        
        # 추론 그래프에서는 Transitive 추론으로 최상위 PineTree까지 모두 조회됨
        qres_inf = self.inf_g.query(CQ_QUERIES["cq8"])
        parents_inf = {str(row.organization_id) for row in qres_inf}
        self.assertIn("AICoEHQ", parents_inf)
        self.assertIn("PineTree", parents_inf, "PineTree should be inferred as parent in materialized graph")

if __name__ == '__main__':
    unittest.main()
