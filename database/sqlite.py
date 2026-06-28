import sqlite3
import json
import os
import uuid
from datetime import datetime
from typing import List, Dict, Any

class DatabaseError(Exception):
    pass

class DatabaseManager:
    def __init__(self, db_path: str = "paperlens.db"):
        self.db_path = db_path
        self.initialize_schema()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def initialize_schema(self) -> None:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Create Papers table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS Papers (
                        id TEXT PRIMARY KEY,
                        title TEXT,
                        authors TEXT,
                        year TEXT,
                        domain TEXT,
                        summary TEXT,
                        jsonContent TEXT,
                        createdAt TEXT
                    )
                ''')
                
                # Migrations
                cursor.execute("PRAGMA table_info(Papers)")
                columns = [info[1] for info in cursor.fetchall()]
                
                def add_col(col_name, col_type="TEXT", default="''"):
                    if col_name not in columns:
                        cursor.execute(f"ALTER TABLE Papers ADD COLUMN {col_name} {col_type} DEFAULT {default}")

                add_col('status', 'TEXT', "'completed'")
                add_col('filename', 'TEXT', "'Unknown'")
                add_col('errorMessage', 'TEXT', 'NULL')
                add_col('abstract', 'TEXT', "''")
                add_col('research_domain', 'TEXT', "''")
                add_col('dataset', 'TEXT', "''")
                add_col('algorithm', 'TEXT', "''")
                add_col('evaluation_metrics', 'TEXT', "'[]'")
                add_col('key_contributions', 'TEXT', "'[]'")
                add_col('keywords', 'TEXT', "'[]'")
                add_col('filepath', 'TEXT', 'NULL')
                
                # Normalize old lowercase statuses to uppercase for consistency
                cursor.execute("UPDATE Papers SET status = 'COMPLETED' WHERE status = 'completed'")
                cursor.execute("UPDATE Papers SET status = 'FAILED' WHERE status = 'error' OR status = 'failed'")
                cursor.execute("UPDATE Papers SET status = 'PROCESSING' WHERE status = 'processing'")
                
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to initialize schema: {e}")

    def create_paper_record(self, filename: str, filepath: str = None) -> str:
        try:
            paper_id = str(uuid.uuid4())
            created_at = datetime.now().isoformat()
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO Papers (id, filename, filepath, status, createdAt)
                    VALUES (?, ?, ?, ?, ?)
                ''', (paper_id, filename, filepath, "processing", created_at))
                conn.commit()
            return paper_id
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to create paper record: {e}")
            
    def update_paper_error(self, paper_id: str, error_message: str) -> None:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE Papers SET status = 'FAILED', errorMessage = ? WHERE id = ?
                ''', (error_message, paper_id))
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to update paper error: {e}")

    def update_paper_success(self, paper_id: str, paper_data: Dict[str, Any]) -> None:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                authors_str = json.dumps(paper_data.get('authors', []))
                keywords_str = json.dumps(paper_data.get('keywords', []))
                eval_metrics_str = json.dumps(paper_data.get('evaluation_metrics', []))
                key_contribs_str = json.dumps(paper_data.get('key_contributions', []))
                json_content = json.dumps(paper_data)
                
                cursor.execute('''
                    UPDATE Papers 
                    SET title = ?, authors = ?, year = ?, research_domain = ?, 
                        abstract = ?, summary = ?, dataset = ?, algorithm = ?,
                        evaluation_metrics = ?, key_contributions = ?, keywords = ?,
                        jsonContent = ?, status = 'COMPLETED'
                    WHERE id = ?
                ''', (
                    paper_data.get('title', ''),
                    authors_str,
                    str(paper_data.get('year', '')),
                    paper_data.get('research_domain', ''),
                    paper_data.get('abstract', ''),
                    paper_data.get('summary', ''),
                    paper_data.get('dataset', ''),
                    paper_data.get('algorithm', ''),
                    eval_metrics_str,
                    key_contribs_str,
                    keywords_str,
                    json_content,
                    paper_id
                ))
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save paper: {e}")

    def delete_paper(self, paper_id: str) -> None:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM Papers WHERE id = ?", (paper_id,))
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to delete paper: {e}")

    def get_dashboard_stats(self) -> Dict[str, Any]:
        stats = {"Total": 0, "COMPLETED": 0, "PROCESSING": 0, "FAILED": 0, "Last Upload": "N/A"}
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT status, COUNT(*) FROM Papers GROUP BY status")
                for row in cursor.fetchall():
                    st_val = str(row[0]).upper()
                    stats[st_val] = row[1]
                    stats["Total"] += row[1]
                    
                cursor.execute("SELECT MAX(createdAt) FROM Papers")
                last = cursor.fetchone()
                if last and last[0]:
                    stats["Last Upload"] = last[0][:16]
        except:
            pass
        return stats

    def get_recent_papers(self, limit: int = 10) -> List[Dict[str, Any]]:
        try:
            with self.get_connection() as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, filename, filepath, status, createdAt, title, errorMessage, jsonContent 
                    FROM Papers 
                    ORDER BY createdAt DESC LIMIT ?
                ''', (limit,))
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to fetch recent papers: {e}")

    def universal_search(self, query: str) -> List[Dict[str, Any]]:
        try:
            with self.get_connection() as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                q = f"%{query}%"
                cursor.execute('''
                    SELECT * FROM Papers 
                    WHERE UPPER(status) = 'COMPLETED' AND (
                        title LIKE ? OR 
                        filename LIKE ? OR 
                        authors LIKE ? OR 
                        keywords LIKE ? OR 
                        research_domain LIKE ? OR 
                        dataset LIKE ? OR 
                        algorithm LIKE ? OR 
                        summary LIKE ?
                    )
                    ORDER BY 
                        (title LIKE ?) DESC,
                        (filename LIKE ?) DESC,
                        createdAt DESC
                ''', (q, q, q, q, q, q, q, q, q, q))
                
                rows = cursor.fetchall()
                
                results = []
                for row in rows:
                    paper = dict(row)
                    paper['authors'] = json.loads(paper['authors']) if paper['authors'] else []
                    paper['keywords'] = json.loads(paper['keywords']) if paper['keywords'] else []
                    paper['evaluation_metrics'] = json.loads(paper['evaluation_metrics']) if paper.get('evaluation_metrics') else []
                    paper['key_contributions'] = json.loads(paper['key_contributions']) if paper.get('key_contributions') else []
                    results.append(paper)
                    
                return results
                
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to search papers: {e}")
