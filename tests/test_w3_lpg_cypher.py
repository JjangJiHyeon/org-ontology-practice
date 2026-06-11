import os
import json
import unittest
from scripts.run_w3_offline_checks import run_offline_checks

class TestW3LpgCypher(unittest.TestCase):
    def setUp(self):
        self.nodes_path = os.path.join("data", "w3-nodes.json")
        self.rels_path = os.path.join("data", "w3-relationships.json")
        self.seed_path = os.path.join("neo4j", "w3_seed.cypher")
        self.clear_path = os.path.join("neo4j", "w3_clear.cypher")
        
        # Ensure files are exported
        # If files don't exist, we can force run export (but assuming export was run before tests)
        self.assertTrue(os.path.exists(self.nodes_path), "nodes.json does not exist. Run export_w3_lpg.py first.")
        self.assertTrue(os.path.exists(self.rels_path), "relationships.json does not exist. Run export_w3_lpg.py first.")

    def test_exported_files_exist(self):
        """Gate 2 & 3: Check if exported files exist"""
        self.assertTrue(os.path.exists(self.nodes_path))
        self.assertTrue(os.path.exists(self.rels_path))
        self.assertTrue(os.path.exists(self.seed_path))
        self.assertTrue(os.path.exists(self.clear_path))

    def test_essential_nodes_exist(self):
        """Gate 2: Check if key nodes exist in exported nodes list"""
        with open(self.nodes_path, "r", encoding="utf-8") as f:
            nodes = json.load(f)
            
        node_ids = {n["id"] for n in nodes}
        self.assertIn("YooJiHyeon", node_ids)
        self.assertIn("AICoE", node_ids)
        self.assertIn("OntologyHQ", node_ids)
        self.assertIn("ManagingDirector", node_ids)
        self.assertIn("PineTree", node_ids)
        
        # Verify types and labels
        yoo = next(n for n in nodes if n["id"] == "YooJiHyeon")
        self.assertIn("Person", yoo["labels"])
        self.assertEqual(yoo["properties"]["label"], "유지현")
        
        aicoe = next(n for n in nodes if n["id"] == "AICoE")
        self.assertIn("OrganizationUnit", aicoe["labels"])
        self.assertIn("Center", aicoe["labels"])
        self.assertEqual(aicoe["properties"]["reportedHeadcount"], 5)

    def test_essential_relationships_exist(self):
        """Gate 2: Check if key relationships exist in exported relationships list"""
        with open(self.rels_path, "r", encoding="utf-8") as f:
            rels = json.load(f)
            
        rel_tuples = {(r["from"], r["type"], r["to"]) for r in rels}
        self.assertIn(("YooJiHyeon", "MEMBER_OF", "AICoE"), rel_tuples)
        self.assertIn(("ChoiHeeBok", "HAS_POSITION", "CEO"), rel_tuples)
        self.assertIn(("AICoEHQ", "HAS_SUB_UNIT", "AICoE"), rel_tuples)
        self.assertIn(("OntologyHQ", "HAS_LEADER", "ChaSangMin"), rel_tuples)

    def test_cypher_files_exist(self):
        """Gate 4: Check if all 8 Cypher query files exist"""
        for i in range(1, 9):
            filename = ""
            if i == 1:
                filename = "cq1_member_of.cypher"
            elif i == 2:
                filename = "cq2_ontology_leader.cypher"
            elif i == 3:
                filename = "cq3_leads_by_person.cypher"
            elif i == 4:
                filename = "cq4_executive_directors.cypher"
            elif i == 5:
                filename = "cq5_ai_coe_sub_units.cypher"
            elif i == 6:
                filename = "cq6_ax1_members.cypher"
            elif i == 7:
                filename = "cq7_reported_headcount.cypher"
            elif i == 8:
                filename = "cq8_org_path.cypher"
                
            path = os.path.join("queries", "w3", filename)
            self.assertTrue(os.path.exists(path), f"Cypher query {path} does not exist.")

    def test_offline_cq_checks_pass(self):
        """Gate 5: Check if offline CQ verification passes successfully"""
        success = run_offline_checks()
        self.assertTrue(success, "Offline CQ verification failed.")

if __name__ == "__main__":
    unittest.main()
