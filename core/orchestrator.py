from core.crawler import Crawler
from core.extractor import Extractor
from core.splitter import split_docs
from core.retriever import get_retriever
from core.generator import generate

class Pipeline:

    async def run(self, domain, datapoints, query, max_depth=2, max_pages=15):
        crawler = Crawler(max_depth=max_depth, max_pages=max_pages)
        extractor = Extractor()

        # Run async crawl
        pages = await crawler.crawl(domain)
        if not pages:
            return {
                "success": False,
                "error": f"Could not crawl any pages from '{domain}'. The domain might be offline, blocking requests, or typed incorrectly.",
                "stats": {
                    "pages_crawled": 0,
                    "total_chars": 0,
                    "urls": []
                }
            }

        docs = extractor.process(pages)
        chunks = split_docs(docs)

        # Calculate statistics
        total_chars = sum(len(doc.get("text", "")) for doc in docs)
        urls_crawled = list(pages.keys())

        retriever = get_retriever(chunks)
        relevant_docs = retriever.get_relevant_documents(query, datapoints)

        context = "\n\n".join([chunk["content"] for chunk in relevant_docs])

        # Generate response from Gemini
        result = generate(context, query, datapoints)

        return {
            "success": True,
            "result": result,
            "stats": {
                "pages_crawled": len(pages),
                "total_chars": total_chars,
                "urls": urls_crawled
            }
        }