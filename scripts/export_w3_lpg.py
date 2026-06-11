import os
import json
from rdflib import Graph, RDF, RDFS, URIRef
from reasoning_utils import materialize_reasoning, PINS

def get_local_name(uri):
    if uri.fragment:
        return uri.fragment
    return str(uri).split("#")[-1].split("/")[-1]

def export_lpg():
    # 1. Load TTL file
    g = Graph()
    ttl_path = os.path.join("ontology", "org-2026.ttl")
    g.parse(ttl_path, format="turtle")
    print(f"[INFO] Loaded ontology from {ttl_path} with {len(g)} triples.")

    # Explicit triples set for determining if a relation is inferred
    explicit_triples = set()
    for s, p, o in g:
        if isinstance(s, URIRef) and isinstance(o, URIRef):
            explicit_triples.add((get_local_name(s), get_local_name(p), get_local_name(o)))

    # 2. Materialize reasoning
    inf_g = materialize_reasoning(g)
    print(f"[INFO] Materialized reasoning. Inferred graph has {len(inf_g)} triples.")

    # 3. Define classes for mapping
    org_classes = {PINS.OrganizationUnit, PINS.Company, PINS.Headquarters, PINS.Division, PINS.Center, PINS.Lab}

    nodes = {}
    
    def get_types(ind):
        return set(inf_g.objects(ind, RDF.type))

    all_subjects = set(inf_g.subjects())
    
    for s in all_subjects:
        if not isinstance(s, URIRef):
            continue
            
        types = get_types(s)
        
        node_labels = []
        is_org = False
        is_person = False
        is_position = False
        
        if PINS.Person in types:
            node_labels.append("Person")
            is_person = True
        elif PINS.Position in types:
            node_labels.append("Position")
            is_position = True
        elif any(t in org_classes for t in types):
            node_labels.append("OrganizationUnit")
            is_org = True
            for sub_cls in [PINS.Company, PINS.Headquarters, PINS.Division, PINS.Center, PINS.Lab]:
                if sub_cls in types:
                    node_labels.append(get_local_name(sub_cls))
        
        if not (is_person or is_position or is_org):
            continue
            
        node_id = get_local_name(s)
        
        labels_ko = [str(o) for o in inf_g.objects(s, RDFS.label) if getattr(o, 'language', None) == 'ko']
        if labels_ko:
            label_val = labels_ko[0]
        else:
            display_names = list(inf_g.objects(s, PINS.displayName))
            if display_names:
                label_val = str(display_names[0])
            else:
                labels_all = list(inf_g.objects(s, RDFS.label))
                if labels_all:
                    label_val = str(labels_all[0])
                else:
                    label_val = node_id
                    
        properties = {
            "label": label_val
        }
        
        if is_org:
            headcount_val = inf_g.value(s, PINS.reportedHeadcount)
            if headcount_val is not None:
                properties["reportedHeadcount"] = int(headcount_val)
                
        nodes[node_id] = {
            "id": node_id,
            "labels": node_labels,
            "properties": properties
        }
        
    print(f"[INFO] Extracted {len(nodes)} nodes.")

    # 4. Extract relationships with inferred metadata
    REL_MAP = {
        PINS.hasLeader: "HAS_LEADER",
        PINS.leads: "LEADS",
        PINS.hasMember: "HAS_MEMBER",
        PINS.memberOf: "MEMBER_OF",
        PINS.hasSubUnit: "HAS_SUB_UNIT",
        PINS.subUnitOf: "SUB_UNIT_OF",
        PINS.hasPosition: "HAS_POSITION"
    }

    relationships = {}
    
    for s, p, o in inf_g:
        if p in REL_MAP:
            s_id = get_local_name(s)
            p_name = get_local_name(p)
            o_id = get_local_name(o)
            
            if s_id in nodes and o_id in nodes:
                rel_key = (s_id, REL_MAP[p], o_id)
                
                # Check if this triple was in the original explicit graph
                is_explicit = (s_id, p_name, o_id) in explicit_triples
                
                # In LPG, if it is explicit in RDF, we mark inferred = false.
                # If there are duplicate paths, we prefer inferred = false.
                is_inferred = not is_explicit
                
                if rel_key in relationships:
                    # If already added, if we find it was explicit, update to false
                    if not is_inferred:
                        relationships[rel_key] = {"inferred": False}
                else:
                    relationships[rel_key] = {"inferred": is_inferred}
                
    rel_list = []
    for r_key, props in sorted(relationships.items()):
        rel_list.append({
            "from": r_key[0],
            "type": r_key[1],
            "to": r_key[2],
            "properties": props
        })
        
    print(f"[INFO] Extracted {len(rel_list)} relationships.")

    # 5. Save data to JSON files
    os.makedirs("data", exist_ok=True)
    nodes_path = os.path.join("data", "w3-nodes.json")
    with open(nodes_path, "w", encoding="utf-8") as f:
        json.dump(list(nodes.values()), f, ensure_ascii=False, indent=2)
        
    rels_path = os.path.join("data", "w3-relationships.json")
    with open(rels_path, "w", encoding="utf-8") as f:
        json.dump(rel_list, f, ensure_ascii=False, indent=2)
        
    print(f"[PASS] Saved {nodes_path} and {rels_path}")

    # 6. Generate neo4j/w3_clear.cypher
    os.makedirs("neo4j", exist_ok=True)
    clear_path = os.path.join("neo4j", "w3_clear.cypher")
    with open(clear_path, "w", encoding="utf-8") as f:
        f.write("// Clear all existing nodes and relationships\n")
        f.write("MATCH (n) DETACH DELETE n;\n")
    print(f"[PASS] Generated {clear_path}")

    # 7. Generate neo4j/w3_seed.cypher
    seed_path = os.path.join("neo4j", "w3_seed.cypher")
    with open(seed_path, "w", encoding="utf-8") as f:
        f.write("// Seed nodes\n")
        for node in sorted(nodes.values(), key=lambda x: x["id"]):
            nid = node["id"]
            labels_str = ":".join(node["labels"])
            props = node["properties"]
            
            prop_pairs = [f'label: "{props["label"]}"']
            if "reportedHeadcount" in props:
                prop_pairs.append(f'reportedHeadcount: {props["reportedHeadcount"]}')
                
            props_str = ", ".join(prop_pairs)
            f.write(f'MERGE (n:{labels_str} {{id: "{nid}"}}) SET n += {{{props_str}}};\n')
            
        f.write("\n// Seed relationships\n")
        for rel in rel_list:
            from_id = rel["from"]
            to_id = rel["to"]
            rel_type = rel["type"]
            inferred_val = "true" if rel["properties"]["inferred"] else "false"
            
            from_node = nodes[from_id]
            to_node = nodes[to_id]
            from_label = from_node["labels"][0]
            to_label = to_node["labels"][0]
            
            f.write(
                f'MATCH (src:{from_label} {{id: "{from_id}"}}) '
                f'MATCH (tgt:{to_label} {{id: "{to_id}"}}) '
                f'MERGE (src)-[r:{rel_type}]->(tgt) '
                f'SET r.inferred = {inferred_val};\n'
            )
            
    print(f"[PASS] Generated {seed_path}")

if __name__ == "__main__":
    export_lpg()
