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

    def save_paper(self, paper_data: Dict[str, Any]) -> str:
        try:
            paper_id = str(uuid.uuid4())
            created_at = datetime.now().isoformat()
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                authors_str = json.dumps(paper_data.get('authors', []))
                json_content = json.dumps(paper_data)
                
                # Insert into Papers
                cursor.execute('''
                    INSERT INTO Papers (id, title, authors, year, domain, summary, jsonContent, createdAt)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    paper_id,
                    paper_data.get('title', ''),
                    authors_str,
                    paper_data.get('year', 0),
                    paper_data.get('domain', ''),
                    paper_data.get('summary', ''),
                    json_content,
                    created_at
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
            
            return paper_id
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save paper: {e}")

    def search_papers(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        try:
            with self.get_connection() as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                base_query = "SELECT DISTINCT p.* FROM Papers p"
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
                    final_query += " " + " ".join(joins)
                if conditions:
                    final_query += " WHERE " + " AND ".join(conditions)
                    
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
