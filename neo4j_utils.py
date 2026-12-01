from neo4j import GraphDatabase

class Neo4jConnection:
    """Small Neo4j repository for TRUTHLENS article records."""
    def __init__(self, uri: str, username: str, password: str):
        self.driver = GraphDatabase.driver(uri, auth=(username, password))
        self.driver.verify_connectivity()

    def test_connection(self):
        try:
            self.driver.verify_connectivity()
            return True
        except Exception:
            return False

    def save_article(self, article: dict):
        query = """
        MERGE (a:Article {title: $title})
        SET a.text = $text,
            a.classification = $classification,
            a.confidence = $confidence,
            a.justification = $justification,
            a.summary = $summary,
            a.source_name = $source,
            a.author = $author,
            a.created_at = $timestamp
        WITH a
        FOREACH (_ IN CASE WHEN $source IS NOT NULL AND $source <> '' THEN [1] ELSE [] END |
            MERGE (s:Source {name: $source})
            MERGE (a)-[:PUBLISHED_BY]->(s))
        FOREACH (_ IN CASE WHEN $author IS NOT NULL AND $author <> '' THEN [1] ELSE [] END |
            MERGE (u:Author {name: $author})
            MERGE (a)-[:WRITTEN_BY]->(u))
        RETURN elementId(a) AS article_id
        """
        params = {
            "title": article.get("title","Untitled"),
            "text": article.get("text",""),
            "classification": article.get("classification","Needs Verification"),
            "confidence": str(article.get("confidence","N/A")),
            "justification": article.get("justification",""),
            "summary": article.get("summary",""),
            "source": article.get("source",""),
            "author": article.get("author",""),
            "timestamp": article.get("timestamp",""),
        }
        with self.driver.session() as session:
            return session.run(query, **params).single()

    def get_article_titles(self, limit=500):
        with self.driver.session() as session:
            result = session.run(
                "MATCH (a:Article) RETURN a.title AS title ORDER BY a.created_at DESC LIMIT $limit",
                limit=limit,
            )
            return [row["title"] for row in result if row["title"]]

    def close(self):
        self.driver.close()
