import re

class SimpleRetriever:
    def __init__(self, chunks, top_k=5):
        self.chunks = chunks
        self.top_k = top_k

    def get_relevant_documents(self, query, datapoints=None):
        # Stop words list to filter out high-frequency low-information words
        stop_words = {
            "is", "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", 
            "of", "with", "about", "by", "from", "that", "this", "these", "those", "it", 
            "its", "they", "them", "their", "what", "which", "who", "whom", "how", "why", 
            "where", "when", "can", "could", "would", "should", "will", "shall", "do", 
            "does", "did", "have", "has", "had", "be", "been", "being", "am", "are", "was", 
            "were", "extract", "chosen", "target", "datapoints", "from", "domain", "context",
            "list", "any", "summarize", "details", "queries", "instructions"
        }
        
        # Tokenize query
        query_tokens = set(re.findall(r"\w+", query.lower()))
        # Filter out stop words
        content_tokens = query_tokens - stop_words

        # If datapoints are provided, enrich search terms with synonyms
        if datapoints:
            datapoint_tokens = set()
            for dp in datapoints:
                datapoint_tokens.update(re.findall(r"\w+", dp.lower()))
                
            synonyms = {
                "founders": ["founder", "ceo", "team", "executive", "board", "leadership", "started", "founded", "co-founder", "creator"],
                "emails": ["email", "contact", "mail", "address", "reach", "support", "@"],
                "products": ["product", "service", "platform", "solution", "app", "offering", "feature", "technology"],
                "address": ["address", "office", "headquarter", "location", "street", "city", "country", "state"],
                "numbers": ["phone", "tel", "contact", "number", "call", "mobile", "telephone"]
            }
            # Add synonyms
            for token in list(datapoint_tokens):
                if token in synonyms:
                    datapoint_tokens.update(synonyms[token])
            
            # Combine content tokens and datapoint tokens
            content_tokens = content_tokens | (datapoint_tokens - stop_words)

        scored = []
        for chunk in self.chunks:
            chunk_content = chunk["content"].lower()
            chunk_tokens = set(re.findall(r"\w+", chunk_content))
            
            # Match count overlap
            score = len(content_tokens & chunk_tokens)
            
            # Boost score if specific high-value patterns exist in the text
            # e.g., if we are looking for emails and the chunk contains a regex email, boost it!
            if "email" in content_tokens or "@" in content_tokens:
                if re.search(r"[\w\.-]+@[\w\.-]+", chunk_content):
                    score += 5
                    
            scored.append((score, chunk))

        # Sort chunks by score descending
        scored.sort(key=lambda item: item[0], reverse=True)
        
        # Select chunks that had at least some match, fall back to top K chunks if zero matches
        top_chunks = [chunk for score, chunk in scored if score > 0][: self.top_k]
        return top_chunks or self.chunks[: self.top_k]


def get_retriever(chunks):
    return SimpleRetriever(chunks)