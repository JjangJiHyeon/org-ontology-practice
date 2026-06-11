import os
import unittest
from rdflib import Graph, Namespace, RDF, OWL, RDFS

class TestRequiredTriples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_dir = os.path.dirname(os.path.abspath(__file__))
        project_dir = os.path.dirname(test_dir)
        cls.ttl_path = os.path.join(project_dir, 'ontology', 'org-2026.ttl')
        cls.g = Graph()
        cls.g.parse(cls.ttl_path, format="turtle")
        cls.PINS = Namespace("http://example.org/pins#")

    def test_required_classes(self):
        required_classes = [
            "Person", "Position", "OrganizationUnit", "Company", 
            "Headquarters", "Division", "Center", "Lab"
        ]
        for c in required_classes:
            with self.subTest(class_name=c):
                self.assertIn((self.PINS[c], RDF.type, OWL.Class), self.g, f"Class '{c}' is missing")

    def test_required_properties(self):
        required_object_props = [
            "hasLeader", "leads", "hasMember", "memberOf", 
            "hasSubUnit", "subUnitOf", "hasPosition"
        ]
        for p in required_object_props:
            with self.subTest(property_name=p):
                self.assertIn((self.PINS[p], RDF.type, OWL.ObjectProperty), self.g, f"ObjectProperty '{p}' is missing")

        required_data_props = [
            "displayName", "reportedHeadcount", "year"
        ]
        for p in required_data_props:
            with self.subTest(property_name=p):
                self.assertIn((self.PINS[p], RDF.type, OWL.DatatypeProperty), self.g, f"DatatypeProperty '{p}' is missing")

    def test_required_individuals(self):
        required_individuals = [
            "PineTree", "ManagementSupportHQ", "StrategyHQ", "SalesHQ", 
            "AX1HQ", "AX2HQ", "OntologyHQ", "AICoEHQ", "AICoE", "AILab",
            "CEO", "SeniorManagingDirector", "ManagingDirector", "TeamLeader", "Member",
            "ChoiHeeBok", "ChaSangMin", "EomGiYeon"
        ]
        for ind in required_individuals:
            with self.subTest(individual_name=ind):
                self.assertIn((self.PINS[ind], RDF.type, OWL.NamedIndividual), self.g, f"NamedIndividual '{ind}' is missing")

    def test_no_typos(self):
        """OCR 오타 인명이 온톨로지 label에 존재하지 않는지 검증 (별도 테스트)"""
        typos = ["차상인", "임기연", "경영진", "정지현", "엄대열", "송원창", "김현주"]
        for t in typos:
            with self.subTest(typo_name=t):
                found = False
                for s, p, o in self.g.triples((None, RDFS.label, None)):
                    if str(o) == t:
                        found = True
                        break
                self.assertFalse(found, f"Typo '{t}' detected in ontology labels")

    def test_corrected_names_exist(self):
        """정정된 정상 인명이 온톨로지 label에 올바르게 존재하는지 검증 (별도 테스트)"""
        corrected = ["차상민", "엄기연", "정영진", "정지원", "엄대엽", "홍원경", "김혁주"]
        for c in corrected:
            with self.subTest(corrected_name=c):
                found = False
                for s, p, o in self.g.triples((None, RDFS.label, None)):
                    if str(o) == c:
                        found = True
                        break
                self.assertTrue(found, f"Corrected name '{c}' is missing in ontology labels")

if __name__ == '__main__':
    unittest.main()
