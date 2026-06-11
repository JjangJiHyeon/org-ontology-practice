from rdflib import Graph, Namespace, RDF, OWL

PINS = Namespace("http://example.org/pins#")

def materialize_reasoning(g: Graph) -> Graph:
    """
    W1 수준의 최소 추론 규칙을 적용하여 암시적 트리플을 추가(Materialize)합니다.
    """
    inf_g = Graph()
    for s, p, o in g:
        inf_g.add((s, p, o))
        
    hasLeader = PINS.hasLeader
    leads = PINS.leads
    hasMember = PINS.hasMember
    memberOf = PINS.memberOf
    hasSubUnit = PINS.hasSubUnit
    subUnitOf = PINS.subUnitOf
    
    # 1. hasLeader subPropertyOf hasMember
    # A hasLeader B => A hasMember B
    for s, o in g.subject_objects(hasLeader):
        inf_g.add((s, hasMember, o))
        
    # 2. hasLeader inverseOf leads
    # A hasLeader B => B leads A
    # B leads A => A hasLeader B
    for s, o in g.subject_objects(hasLeader):
        inf_g.add((o, leads, s))
    for s, o in g.subject_objects(leads):
        inf_g.add((o, hasLeader, s))
        
    # 3. hasMember inverseOf memberOf
    # A hasMember B <=> B memberOf A
    temp_g = Graph()
    for s, o in inf_g.subject_objects(hasMember):
        temp_g.add((o, memberOf, s))
    for s, o in inf_g.subject_objects(memberOf):
        temp_g.add((o, hasMember, s))
    for s, p, o in temp_g:
        inf_g.add((s, p, o))
        
    # 4. hasSubUnit inverseOf subUnitOf
    # A hasSubUnit B <=> B subUnitOf A
    temp_g = Graph()
    for s, o in inf_g.subject_objects(hasSubUnit):
        temp_g.add((o, subUnitOf, s))
    for s, o in inf_g.subject_objects(subUnitOf):
        temp_g.add((o, hasSubUnit, s))
    for s, p, o in temp_g:
        inf_g.add((s, p, o))
        
    # 5. subUnitOf Transitive Closure
    # A subUnitOf B, B subUnitOf C => A subUnitOf C
    changed = True
    while changed:
        changed = False
        new_relations = set()
        for a, b in inf_g.subject_objects(subUnitOf):
            for b_prime, c in inf_g.subject_objects(subUnitOf):
                if b == b_prime:
                    if (a, subUnitOf, c) not in inf_g:
                        new_relations.add((a, subUnitOf, c))
        if new_relations:
            for triple in new_relations:
                inf_g.add(triple)
            changed = True
            
    # 6. hasSubUnit Transitive Closure
    # A hasSubUnit B, B hasSubUnit C => A hasSubUnit C
    changed = True
    while changed:
        changed = False
        new_relations = set()
        for a, b in inf_g.subject_objects(hasSubUnit):
            for b_prime, c in inf_g.subject_objects(hasSubUnit):
                if b == b_prime:
                    if (a, hasSubUnit, c) not in inf_g:
                        new_relations.add((a, hasSubUnit, c))
        if new_relations:
            for triple in new_relations:
                inf_g.add(triple)
            changed = True
            
    return inf_g
