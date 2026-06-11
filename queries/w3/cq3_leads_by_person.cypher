// CQ3: 차상민은 어떤 조직을 이끄는가?
MATCH (p:Person {id: "ChaSangMin"})-[:LEADS]->(o:OrganizationUnit)
RETURN p.id AS person_id, p.label AS person_label, o.id AS organization_id, o.label AS organization_label;
