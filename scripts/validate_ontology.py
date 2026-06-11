import os
import sys
from rdflib import Graph, Namespace, RDF, OWL, RDFS

def run_validation():
    # 경로 설정
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    ttl_path = os.path.join(project_dir, 'ontology', 'org-2026.ttl')
    
    if not os.path.exists(ttl_path):
        print(f"[FAIL] TTL file not found at {ttl_path}", file=sys.stderr)
        return False
        
    g = Graph()
    try:
        g.parse(ttl_path, format="turtle")
        print("[PASS] TTL File Parsing Success")
    except Exception as e:
        print(f"[FAIL] TTL File Parsing Error: {e}", file=sys.stderr)
        return False
        
    # 네임스페이스 정의
    PINS = Namespace("http://example.org/pins#")
    
    errors = 0
    
    # 1. 필수 클래스 검사
    required_classes = [
        "Person", "Position", "OrganizationUnit", "Company", 
        "Headquarters", "Division", "Center", "Lab"
    ]
    for c in required_classes:
        class_uri = PINS[c]
        if (class_uri, RDF.type, OWL.Class) in g:
            print(f"[PASS] Class '{c}' exists")
        else:
            print(f"[FAIL] Class '{c}' is missing")
            errors += 1
            
    # 2. 필수 속성 검사 (Object & Data Properties)
    required_object_props = [
        "hasLeader", "leads", "hasMember", "memberOf", 
        "hasSubUnit", "subUnitOf", "hasPosition"
    ]
    for p in required_object_props:
        prop_uri = PINS[p]
        if (prop_uri, RDF.type, OWL.ObjectProperty) in g:
            print(f"[PASS] ObjectProperty '{p}' exists")
        else:
            print(f"[FAIL] ObjectProperty '{p}' is missing")
            errors += 1
            
    required_data_props = [
        "displayName", "reportedHeadcount", "year"
    ]
    for p in required_data_props:
        prop_uri = PINS[p]
        if (prop_uri, RDF.type, OWL.DatatypeProperty) in g:
            print(f"[PASS] DatatypeProperty '{p}' exists")
        else:
            print(f"[FAIL] DatatypeProperty '{p}' is missing")
            errors += 1
            
    # 3. 필수 인스턴스 검사
    required_individuals = [
        "PineTree", "ManagementSupportHQ", "StrategyHQ", "SalesHQ", 
        "AX1HQ", "AX2HQ", "OntologyHQ", "AICoEHQ", "AICoE", "AILab",
        "CEO", "SeniorManagingDirector", "ManagingDirector", "TeamLeader", "Member",
        "ChoiHeeBok", "ChaSangMin", "EomGiYeon"
    ]
    for ind in required_individuals:
        ind_uri = PINS[ind]
        if (ind_uri, RDF.type, OWL.NamedIndividual) in g:
            print(f"[PASS] NamedIndividual '{ind}' exists")
        else:
            print(f"[FAIL] NamedIndividual '{ind}' is missing")
            errors += 1

    # 4. OCR 오타 인물 정정 검증
    typos = ["차상인", "임기연", "경영진", "정지현", "엄대열", "송원창", "김현주"]
    corrected = ["차상민", "엄기연", "정영진", "정지원", "엄대엽", "홍원경", "김혁주"]
    
    # 그래프에 typos가 label로 존재하는지 검사
    for t in typos:
        found = False
        for s, p, o in g.triples((None, RDFS.label, None)):
            if str(o) == t:
                found = True
                break
        if found:
            print(f"[FAIL] Typos detected: '{t}' should not exist in labels")
            errors += 1
        else:
            print(f"[PASS] Typos verified: '{t}' does not exist")
            
    # 올바른 정정 단어들이 존재하는지 검사
    for c in corrected:
        found = False
        for s, p, o in g.triples((None, RDFS.label, None)):
            if str(o) == c:
                found = True
                break
        if found:
            print(f"[PASS] Corrected name verified: '{c}' exists")
        else:
            print(f"[FAIL] Corrected name is missing: '{c}' should exist")
            errors += 1

    if errors == 0:
        print("\n=== All basic validations PASSED! ===")
        return True
    else:
        print(f"\n=== Validation FAILED with {errors} errors! ===", file=sys.stderr)
        return False

if __name__ == '__main__':
    success = run_validation()
    sys.exit(0 if success else 1)
