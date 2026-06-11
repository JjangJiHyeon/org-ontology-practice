// CQ8: 유지현이 속한 조직의 상위 조직 경로는 무엇인가?
MATCH (p:Person {id: "YooJiHyeon"})-[:MEMBER_OF]->(org:OrganizationUnit)
MATCH path = (org)-[:SUB_UNIT_OF*1..]->(parent:OrganizationUnit)
WHERE all(r IN relationships(path) WHERE coalesce(r.inferred, false) = false)
RETURN
  parent.id AS organization_id,
  parent.label AS organization_label,
  length(path) AS depth
ORDER BY depth, organization_id;
