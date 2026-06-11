// CQ2: 온톨로지본부의 책임자는 누구인가?
MATCH (o:OrganizationUnit {id: "OntologyHQ"})-[:HAS_LEADER]->(p:Person)
RETURN o.id AS organization_id, o.label AS organization_label, p.id AS person_id, p.label AS person_label;
