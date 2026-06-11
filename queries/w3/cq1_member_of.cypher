// CQ1: 유지현은 어느 조직에 속해 있는가?
MATCH (p:Person {id: "YooJiHyeon"})-[:MEMBER_OF]->(o:OrganizationUnit)
RETURN p.id AS person_id, p.label AS person_label, o.id AS organization_id, o.label AS organization_label;
