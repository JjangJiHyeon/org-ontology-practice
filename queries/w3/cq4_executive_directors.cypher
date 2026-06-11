// CQ4: 상무 직급자는 누구인가?
MATCH (p:Person)-[:HAS_POSITION]->(pos:Position {id: "ManagingDirector"})
RETURN p.id AS person_id, p.label AS person_label, pos.id AS position_id, pos.label AS position_label;
