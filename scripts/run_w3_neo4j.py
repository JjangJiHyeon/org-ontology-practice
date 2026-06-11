import os
import json
from dotenv import load_dotenv
from neo4j import GraphDatabase

def run_cypher_file(session, file_path):
    print(f"[INFO] Executing Cypher file: {file_path}")
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    # Remove single line comments
    clean_lines = []
    for line in content.split("\n"):
        if not line.strip().startswith("//") and line.strip():
            clean_lines.append(line)
            
    # Split by semicolon to execute separate statements
    statements = " ".join(clean_lines).split(";")
    for stmt in statements:
        stmt = stmt.strip()
        if stmt:
            session.run(stmt)

def run_query(session, file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        query = f.read()
    
    # Remove cypher comments for clean execution
    clean_lines = []
    for line in query.split("\n"):
        if not line.strip().startswith("//") and line.strip():
            clean_lines.append(line)
    clean_query = "\n".join(clean_lines)
    
    result = session.run(clean_query)
    return [dict(record) for record in result]

def run_live_checks():
    # Load environment variables
    load_dotenv()
    
    uri = os.getenv("NEO4J_URI")
    user = os.getenv("NEO4J_USER")
    password = os.getenv("NEO4J_PASSWORD")
    
    if not uri or not user or not password:
        print("[SKIP] Neo4j credentials not configured; skip live check.")
        print("  Please configure NEO4J_URI, NEO4J_USER, and NEO4J_PASSWORD in your .env file to enable live checks.")
        return True
        
    print(f"[INFO] Attempting to connect to Neo4j at {uri} ...")
    
    try:
        driver = GraphDatabase.driver(uri, auth=(user, password))
        # Verify connection
        driver.verify_connectivity()
        print("[PASS] Connected to Neo4j successfully.")
    except Exception as e:
        print(f"[FAIL] Failed to connect to Neo4j: {e}")
        return False
        
    all_passed = True
    try:
        with driver.session() as session:
            # 1. Clear database (Always do this for clear validation state, but warn)
            print("[WARNING] Clearing existing Neo4j data...")
            run_cypher_file(session, os.path.join("neo4j", "w3_clear.cypher"))
            
            # 2. Seed database
            print("[INFO] Seeding Neo4j data...")
            run_cypher_file(session, os.path.join("neo4j", "w3_seed.cypher"))
            
            # 3. Load expectations
            expected_path = os.path.join("harness", "w3-expected-results.json")
            with open(expected_path, "r", encoding="utf-8") as f:
                expected_data = json.load(f)
                
            print("\n=== W3 Live Neo4j Competency Question Verification ===")
            
            for cq_item in expected_data["cqs"]:
                cq_id = cq_item["cq_id"].upper()
                question = cq_item["question"]
                expected = cq_item["expected"]
                
                # Run actual query
                query_filename = f"{cq_id.lower()}_"
                if cq_id == "CQ1":
                    query_filename += "member_of.cypher"
                elif cq_id == "CQ2":
                    query_filename += "ontology_leader.cypher"
                elif cq_id == "CQ3":
                    query_filename += "leads_by_person.cypher"
                elif cq_id == "CQ4":
                    query_filename += "executive_directors.cypher"
                elif cq_id == "CQ5":
                    query_filename += "ai_coe_sub_units.cypher"
                elif cq_id == "CQ6":
                    query_filename += "ax1_members.cypher"
                elif cq_id == "CQ7":
                    query_filename += "reported_headcount.cypher"
                elif cq_id == "CQ8":
                    query_filename += "org_path.cypher"
                    
                query_path = os.path.join("queries", "w3", query_filename)
                
                if not os.path.exists(query_path):
                    print(f"  [FAIL] Query file {query_path} does not exist!")
                    all_passed = False
                    continue
                    
                actual = run_query(session, query_path)
                
                # Normalize logic for set comparison
                def normalize_item(item):
                    norm = {}
                    for k, v in item.items():
                        if isinstance(v, str):
                            norm[k] = v.strip()
                        else:
                            norm[k] = v
                    return frozenset(norm.items())

                expected_set = {normalize_item(i) for i in expected}
                actual_set = {normalize_item(i) for i in actual}

                print(f"\nEvaluating {cq_id}: '{question}'")
                print(f"  Expected: {expected}")
                print(f"  Actual:   {actual}")

                if expected_set == actual_set:
                    print(f"  [PASS] {cq_id} passed.")
                else:
                    print(f"  [FAIL] {cq_id} failed!")
                    all_passed = False
                    
        print("\n" + "="*50)
        if all_passed:
            print("W3 Live Neo4j checks PASSED")
            return True
        else:
            print("W3 Live Neo4j checks FAILED")
            return False
            
    except Exception as e:
        print(f"[FAIL] Error occurred during Live Check: {e}")
        return False
    finally:
        driver.close()

if __name__ == "__main__":
    run_live_checks()
