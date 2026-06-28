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
                        year INTEGER,
                        domain TEXT,
                        summary TEXT,
                        jsonContent TEXT,
                        createdAt TEXT
                    )
                ''')
                
                # Migration: Add status, filename, errorMessage if they don't exist
                cursor.execute("PRAGMA table_info(Papers)")
                columns = [info[1] for info in cursor.fetchall()]
                
                if 'status' not in columns:
                    cursor.execute("ALTER TABLE Papers ADD COLUMN status TEXT DEFAULT 'completed'")
                if 'filename' not in columns:
                    cursor.execute("ALTER TABLE Papers ADD COLUMN filename TEXT DEFAULT 'Unknown'")
                if 'errorMessage' not in columns:
                    cursor.execute("ALTER TABLE Papers ADD COLUMN errorMessage TEXT")
                
                # Create Keywords table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS Keywords (
                        paperId TEXT,
                        keyword TEXT,
                        FOREIGN KEY(paperId) REFERENCES Papers(id)
                    )
                ''')
                
                # Create Datasets table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS Datasets (
                        paperId TEXT,
                        datasetName TEXT,
                        FOREIGN KEY(paperId) REFERENCES Papers(id)
                    )
                ''')
                
                # Create Algorithms table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS Algorithms (
                        paperId TEXT,
                        algorithmName TEXT,
                        FOREIGN KEY(paperId) REFERENCES Papers(id)
                    )
                ''')
                
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to initialize schema: {e}")

    def create_paper_record(self, filename: str) -> str:
        """Create a placeholder record for a paper that is about to be processed."""
        try:
            paper_id = str(uuid.uuid4())
            created_at = datetime.now().isoformat()
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO Papers (id, filename, status, createdAt)
                    VALUES (?, ?, ?, ?)
                ''', (paper_id, filename, "processing", created_at))
                conn.commit()
            return paper_id
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to create paper record: {e}")
            
    def update_paper_error(self, paper_id: str, error_message: str) -> None:
        """Mark a paper as failed."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE Papers SET status = 'error', errorMessage = ? WHERE id = ?
                ''', (error_message, paper_id))
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to update paper error: {e}")

    def update_paper_success(self, paper_id: str, paper_data: Dict[str, Any]) -> None:
        """Update a paper record with successfully extracted data."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                authors_str = json.dumps(paper_data.get('authors', []))
                json_content = json.dumps(paper_data)
                
                cursor.execute('''
                    UPDATE Papers 
                    SET title = ?, authors = ?, year = ?, domain = ?, summary = ?, jsonContent = ?, status = 'completed'
                    WHERE id = ?
                ''', (
                    paper_data.get('title', ''),
                    authors_str,
                    paper_data.get('year', 0),
                    paper_data.get('domain', ''),
                    paper_data.get('summary', ''),
                    json_content,
                    paper_id
                ))
                
                # Insert Keywords
                for keyword in paper_data.get('keywords', []):
                    cursor.execute('INSERT INTO Keywords (paperId, keyword) VALUES (?, ?)', (paper_id, keyword))
                    
                # Insert Datasets
                for dataset in paper_data.get('datasets', []):
                    cursor.execute('INSERT INTO Datasets (paperId, datasetName) VALUES (?, ?)', (paper_id, dataset))
                    
                # Insert Algorithms
                for algo in paper_data.get('algorithms', []):
                    cursor.execute('INSERT INTO Algorithms (paperId, algorithmName) VALUES (?, ?)', (paper_id, algo))
                    
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save paper: {e}")

    def save_paper(self, paper_data: Dict[str, Any]) -> str:
        """Legacy method for synchronous saving (optional fallback)."""
        paper_id = self.create_paper_record(paper_data.get('title', 'Unknown.pdf'))
        self.update_paper_success(paper_id, paper_data)
        return paper_id

    def get_recent_papers(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recently uploaded papers for the status dashboard."""
        try:
            with self.get_connection() as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, filename, status, createdAt, title, errorMessage 
                    FROM Papers 
                    ORDER BY createdAt DESC LIMIT ?
                ''', (limit,))
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to fetch recent papers: {e}")

    def search_papers(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        try:
            with self.get_connection() as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                # Only search successfully processed papers
                base_query = "SELECT DISTINCT p.* FROM Papers p WHERE p.status = 'completed'"
                joins = []
                conditions = []
                params = []
                
                # Construct query dynamically based on provided filters
                if query.get('keyword'):
                    joins.append("JOIN Keywords k ON p.id = k.paperId")
                    conditions.append("k.keyword LIKE ?")
                    params.append(f"%{query['keyword']}%")
                    
                if query.get('dataset'):
                    joins.append("JOIN Datasets d ON p.id = d.paperId")
                    conditions.append("d.datasetName LIKE ?")
                    params.append(f"%{query['dataset']}%")
                    
                if query.get('algorithm'):
                    joins.append("JOIN Algorithms a ON p.id = a.paperId")
                    conditions.append("a.algorithmName LIKE ?")
                    params.append(f"%{query['algorithm']}%")
                    
                if query.get('domain'):
                    conditions.append("p.domain LIKE ?")
                    params.append(f"%{query['domain']}%")
                    
                if query.get('year'):
                    conditions.append("p.year = ?")
                    params.append(query['year'])
                    
                if query.get('title'):
                    conditions.append("p.title LIKE ?")
                    params.append(f"%{query['title']}%")
                    
                if query.get('author'):
                    conditions.append("p.authors LIKE ?")
                    params.append(f"%{query['author']}%")
                
                final_query = base_query
                if joins:
                    final_query = "SELECT DISTINCT p.* FROM Papers p " + " ".join(joins) + " WHERE p.status = 'completed'"
                if conditions:
                    final_query += " AND " + " AND ".join(conditions)
                    
                cursor.execute(final_query, params)
                rows = cursor.fetchall()
                
                results = []
                for row in rows:
                    paper = dict(row)
                    paper['authors'] = json.loads(paper['authors']) if paper['authors'] else []
                    results.append(paper)
                    
                return results
                
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to search papers: {e}")
