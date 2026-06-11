import os
import sys

def convert_ttl_to_xml():
    # 현재 스크립트 위치 기준 경로 계산
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    
    ttl_path = os.path.join(project_dir, 'ontology', 'org-2026.ttl')
    owl_path = os.path.join(project_dir, 'ontology', 'org-2026.owl')
    
    if not os.path.exists(ttl_path):
        print(f"Error: Turtle file not found at {ttl_path}", file=sys.stderr)
        return False
        
    try:
        from rdflib import Graph
    except ImportError:
        print("rdflib is not installed. Installing rdflib...", flush=True)
        import subprocess
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "rdflib"])
            from rdflib import Graph
        except Exception as e:
            print(f"Failed to install rdflib automatically: {e}", file=sys.stderr)
            print("Please install rdflib manually using: pip install rdflib", file=sys.stderr)
            return False
        
    print(f"Parsing {ttl_path} ...")
    g = Graph()
    try:
        g.parse(ttl_path, format="turtle")
    except Exception as e:
        print(f"Error parsing Turtle file: {e}", file=sys.stderr)
        return False
    
    print(f"Serializing to XML format (RDF/XML) at {owl_path} ...")
    try:
        g.serialize(destination=owl_path, format="xml")
        print("Conversion completed successfully!")
        return True
    except Exception as e:
        print(f"Error serializing to XML: {e}", file=sys.stderr)
        return False

if __name__ == '__main__':
    convert_ttl_to_xml()
