// CQ6: AX1본부의 구성원은 누구인가?
MATCH (hq:OrganizationUnit {id: "AX1HQ"})-[:HAS_MEMBER]->(p:Person)
RETURN p.id AS person_id, p.label AS person_label;
