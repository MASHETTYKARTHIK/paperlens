import sqlite3
import json
import os
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional

class DatabaseError(Exception):
    """Exception raised for database-related errors."""
    pass

class DatabaseManager:
    """Manages the SQLite database for PaperLens Offline."""

    def __init__(self, db_path: str = "paperlens.db") -> None:
        self.db_path = db_path
        self.initialize_schema()

    def get_connection(self) -> sqlite3.Connection:
        """Get a connection to the SQLite database."""
        return sqlite3.connect(self.db_path)

    def initialize_schema(self) -> None:
        """Initialize the database schema if it doesn't exist."""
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
                add_col('isFavorite', 'INTEGER', '0')
                add_col('isPinned', 'INTEGER', '0')
                add_col('methodology', 'TEXT', "''")
                
                # Normalize old lowercase statuses to uppercase for consistency
                cursor.execute("UPDATE Papers SET status = 'COMPLETED' WHERE status = 'completed'")
                cursor.execute("UPDATE Papers SET status = 'FAILED' WHERE status = 'error' OR status = 'failed'")
                cursor.execute("UPDATE Papers SET status = 'PROCESSING' WHERE status = 'processing'")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_papers_status ON Papers(status)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_papers_created ON Papers(createdAt)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_papers_title ON Papers(title)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_papers_domain ON Papers(research_domain)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_papers_flags ON Papers(isPinned, isFavorite)")
                
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to initialize schema: {e}")

    def create_paper_record(self, filename: str, filepath: Optional[str] = None) -> str:
        """
        Create a new paper record with PROCESSING status.
        
        Args:
            filename (str): The name of the file.
            filepath (Optional[str]): The path to the file.
            
        Returns:
            str: The generated paper ID.
        """
        try:
            paper_id = str(uuid.uuid4())
            created_at = datetime.now().isoformat()
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO Papers (id, filename, filepath, status, createdAt)
                    VALUES (?, ?, ?, ?, ?)
                ''', (paper_id, filename, filepath, "PROCESSING", created_at))
                conn.commit()
            return paper_id
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to create paper record: {e}")
            
    def update_paper_error(self, paper_id: str, error_message: str) -> None:
        """
        Update the status of a paper to FAILED and set the error message.
        
        Args:
            paper_id (str): The ID of the paper.
            error_message (str): The error message.
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE Papers SET status = 'FAILED', errorMessage = ? WHERE id = ?
                ''', (error_message, paper_id))
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to update paper error: {e}")

    def update_paper_filepath(self, paper_id: str, filepath: str) -> None:
        """Persist the saved PDF path for downloads and previews."""

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE Papers SET filepath = ? WHERE id = ?", (filepath, paper_id))
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to update paper file path: {e}")

    def update_paper_success(self, paper_id: str, paper_data: Dict[str, Any]) -> None:
        """
        Update a paper record with successful extraction data.
        
        Args:
            paper_id (str): The ID of the paper.
            paper_data (Dict[str, Any]): The extracted data.
        """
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
                        methodology = ?,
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
                    paper_data.get('methodology', ''),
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
        """
        Delete a paper record from the database.
        
        Args:
            paper_id (str): The ID of the paper.
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM Papers WHERE id = ?", (paper_id,))
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to delete paper: {e}")

    def set_paper_flag(self, paper_id: str, flag_name: str, enabled: bool) -> None:
        """Set a boolean paper flag used by the library UI."""

        if flag_name not in {"isFavorite", "isPinned"}:
            raise DatabaseError(f"Unsupported paper flag: {flag_name}")

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    f"UPDATE Papers SET {flag_name} = ? WHERE id = ?",
                    (1 if enabled else 0, paper_id),
                )
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to update paper flag: {e}")

    def get_dashboard_stats(self) -> Dict[str, Any]:
        """
        Get statistics for the dashboard.
        
        Returns:
            Dict[str, Any]: A dictionary of dashboard statistics.
        """
        stats = {
            "Total": 0,
            "COMPLETED": 0,
            "PROCESSING": 0,
            "FAILED": 0,
            "Last Upload": "N/A",
            "Authors": 0,
            "Domains": 0,
            "Algorithms": 0,
            "Datasets": 0,
            "Favorites": 0,
            "Pinned": 0,
            "Storage": "0 KB",
            "Success Rate": "0%",
        }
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

                cursor.execute(
                    "SELECT authors, research_domain, algorithm, dataset, isFavorite, isPinned "
                    "FROM Papers WHERE UPPER(status) = 'COMPLETED'"
                )
                authors = set()
                domains = set()
                algorithms = set()
                datasets = set()
                for row in cursor.fetchall():
                    for author in self._decode_json_list(row[0]):
                        if author:
                            authors.add(author.strip().lower())
                    if row[1]:
                        domains.add(str(row[1]).strip().lower())
                    if row[2]:
                        algorithms.add(str(row[2]).strip().lower())
                    if row[3]:
                        datasets.add(str(row[3]).strip().lower())
                    stats["Favorites"] += int(row[4] or 0)
                    stats["Pinned"] += int(row[5] or 0)

                stats["Authors"] = len(authors)
                stats["Domains"] = len(domains)
                stats["Algorithms"] = len(algorithms)
                stats["Datasets"] = len(datasets)
                completed = stats.get("COMPLETED", 0)
                failed = stats.get("FAILED", 0)
                finished = completed + failed
                stats["Success Rate"] = f"{round((completed / finished) * 100)}%" if finished else "0%"
                if os.path.exists(self.db_path):
                    size_kb = os.path.getsize(self.db_path) / 1024
                    stats["Storage"] = f"{size_kb:.1f} KB"
        except (OSError, sqlite3.Error, TypeError, ValueError, json.JSONDecodeError):
            return stats
        return stats

    def get_recent_papers(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get the most recent papers.
        
        Args:
            limit (int): The maximum number of papers to return. Defaults to 10.
            
        Returns:
            List[Dict[str, Any]]: A list of paper records.
        """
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

    def get_filter_options(self) -> Dict[str, List[str]]:
        """Return completed-paper filter values for the search dashboard."""

        options = {"domains": [], "years": [], "algorithms": [], "datasets": []}
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                for key, column in (
                    ("domains", "research_domain"),
                    ("years", "year"),
                    ("algorithms", "algorithm"),
                    ("datasets", "dataset"),
                ):
                    cursor.execute(
                        f"""
                        SELECT DISTINCT {column}
                        FROM Papers
                        WHERE UPPER(status) = 'COMPLETED'
                          AND {column} IS NOT NULL
                          AND TRIM({column}) != ''
                        ORDER BY {column}
                        """
                    )
                    options[key] = [str(row[0]) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to fetch filter options: {e}")
        return options

    def universal_search(
        self,
        query: str,
        domain: Optional[str] = None,
        year: Optional[str] = None,
        algorithm: Optional[str] = None,
        dataset: Optional[str] = None,
        sort_by: str = "Newest",
    ) -> List[Dict[str, Any]]:
        try:
            with self.get_connection() as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                q = f"%{query}%"
                params = [q, q, q, q, q, q, q, q]
                filters = ""
                if domain and domain != "All":
                    filters += " AND research_domain = ?"
                    params.append(domain)
                if year and year != "All":
                    filters += " AND year = ?"
                    params.append(year)
                if algorithm and algorithm != "All":
                    filters += " AND algorithm = ?"
                    params.append(algorithm)
                if dataset and dataset != "All":
                    filters += " AND dataset = ?"
                    params.append(dataset)

                order_by = {
                    "Newest": "isPinned DESC, createdAt DESC",
                    "Oldest": "isPinned DESC, createdAt ASC",
                    "Title A-Z": "isPinned DESC, title COLLATE NOCASE ASC",
                    "Favorites": "isPinned DESC, isFavorite DESC, createdAt DESC",
                }.get(sort_by, "isPinned DESC, createdAt DESC")

                params.extend([q, q])
                cursor.execute(f'''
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
                    {filters}
                    ORDER BY 
                        (title LIKE ?) DESC,
                        (filename LIKE ?) DESC,
                        {order_by}
                ''', params)
                
                rows = cursor.fetchall()
                
                results = []
                for row in rows:
                    paper = dict(row)
                    paper['authors'] = self._decode_json_list(paper.get('authors'))
                    paper['keywords'] = self._decode_json_list(paper.get('keywords'))
                    paper['evaluation_metrics'] = self._decode_json_list(paper.get('evaluation_metrics'))
                    paper['key_contributions'] = self._decode_json_list(paper.get('key_contributions'))
                    results.append(paper)
                    
                return results
                
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to search papers: {e}")

    @staticmethod
    def _decode_json_list(value: Any) -> List[str]:
        """Decode JSON list columns without failing page rendering."""

        if not value:
            return []
        try:
            decoded = json.loads(value)
            if isinstance(decoded, list):
                return [str(item) for item in decoded if item]
        except (TypeError, json.JSONDecodeError):
            return []
        return []
