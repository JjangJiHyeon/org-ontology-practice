// CQ5: AI CoE본부 산하에는 어떤 조직이 있는가?
MATCH (hq:OrganizationUnit {id: "AICoEHQ"})-[:HAS_SUB_UNIT]->(o:OrganizationUnit)
RETURN o.id AS organization_id, o.label AS organization_label;
