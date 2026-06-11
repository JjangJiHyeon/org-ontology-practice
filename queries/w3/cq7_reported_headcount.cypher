// CQ7: 조직별 표시 인원 수는 몇 명인가?
MATCH (o:OrganizationUnit)
WHERE o.reportedHeadcount IS NOT NULL
RETURN o.id AS organization_id, o.label AS organization_label, o.reportedHeadcount AS reportedHeadcount;
