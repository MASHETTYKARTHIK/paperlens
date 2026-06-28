import re
from typing import List

class TextChunker:
    """A utility class for chunking large text into smaller semantic sections."""
    
    @staticmethod
    def chunk_text(text: str, max_chunk_words: int = 1000, overlap_words: int = 200) -> List[str]:
        """
        Chunks text into logical sections for LLM processing.
        Attempts semantic chunking first based on headings, falling back to overlapping word chunks.
        
        Args:
            text (str): The input text to be chunked.
            max_chunk_words (int, optional): The maximum number of words per chunk. Defaults to 1000.
            overlap_words (int, optional): The number of overlapping words between chunks if falling back to word chunking. Defaults to 200.
            
        Returns:
            List[str]: A list of text chunks.
        """
        
        # Try semantic splitting by common academic headings
        headings_pattern = r"(?i)\n(?:(?:\d+\.?\d*)\s*)?(Abstract|Introduction|Related Work|Background|Methodology|Methods|Proposed Method|Experiments|Results|Evaluation|Discussion|Conclusion|References)\b"
        
        sections = re.split(headings_pattern, text)
        
        chunks = []
        if len(sections) > 1:
            # Reconstruct sections (re.split keeps the capture groups)
            # The first element is text before the first matched heading
            current_chunk = sections[0].strip()
            
            for i in range(1, len(sections), 2):
                heading = sections[i]
                content = sections[i+1] if i+1 < len(sections) else ""
                
                section_text = f"{heading}\n{content}".strip()
                
                if len(current_chunk.split()) + len(section_text.split()) <= max_chunk_words:
                    current_chunk += "\n\n" + section_text
                else:
                    if current_chunk:
                        chunks.append(current_chunk)
                    
                    # If a single section is too long, we need to word-chunk it
                    if len(section_text.split()) > max_chunk_words:
                        chunks.extend(TextChunker._word_chunk(section_text, max_chunk_words, overlap_words))
                        current_chunk = ""
                    else:
                        current_chunk = section_text
                        
            if current_chunk:
                chunks.append(current_chunk)
        else:
            # Fallback to pure word overlap chunking if no headings are found
            chunks = TextChunker._word_chunk(text, max_chunk_words, overlap_words)
            
        return chunks
        
    @staticmethod
    def _word_chunk(text: str, chunk_size: int, overlap: int) -> List[str]:
        """
        Fallback method to chunk text purely by word count with an overlap.
        
        Args:
            text (str): The input text.
            chunk_size (int): The maximum number of words per chunk.
            overlap (int): The number of words to overlap between chunks.
            
        Returns:
            List[str]: A list of word-chunked strings.
        """
        words = text.split()
        chunks = []
        
        i = 0
        while i < len(words):
            chunk_words = words[i:i + chunk_size]
            chunks.append(" ".join(chunk_words))
            i += (chunk_size - overlap)
            
        return chunks
