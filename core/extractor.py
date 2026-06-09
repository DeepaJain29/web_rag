from bs4 import BeautifulSoup
import re

class Extractor:

    def clean_text(self, html):
        soup = BeautifulSoup(html, "html.parser")

        for tag in soup(["script", "style"]):
            tag.decompose()

        return soup.get_text(separator=" ", strip=True)

    def extract_emails(self, text):
        return list(set(re.findall(r"[\w\.-]+@[\w\.-]+", text)))

    def process(self, pages):
        documents = []

        for url, html in pages.items():
            text = self.clean_text(html)

            documents.append({
                "url": url,
                "text": text,
                "emails": self.extract_emails(text)
            })

        return documents