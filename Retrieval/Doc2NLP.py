import os
import re
import string


class TextNormalization:
    def __init__(self, txt):
        self.text = txt
        self.tokens = []

    # 1. Text extraction
    def text_extraction(self):
        path = str(self.text)
        if os.path.isfile(path):
            if path.lower().endswith(".pdf"):
                from langchain_community.document_loaders import PyPDFLoader
                pages = PyPDFLoader(path).load()
                self.text = "\n\n".join(p.page_content for p in pages)
            else:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    self.text = f.read()
        return self.text

    # 2. Remove HTML tags
    def remove_html_tags(self):
        self.text = re.sub(r"<[^>]+>", " ", self.text)
        return self.text

    # 3. Remove URLs
    def remove_urls(self):
        self.text = re.sub(r"https?://\S+|www\.\S+", " ", self.text)
        return self.text

    # 4. Lowercase
    def to_lowercase(self):
        self.text = self.text.lower()
        return self.text

    # 5. Expand contractions
    def expand_contractions(self):
        import contractions
        self.text = contractions.fix(self.text)
        return self.text

    # 6. Remove emojis
    def remove_emojis(self):
        import emoji
        self.text = emoji.replace_emoji(self.text, "")
        return self.text

    # 7. Correct spelling
    def correct_spelling(self):
        from textblob import TextBlob
        self.text = str(TextBlob(self.text).correct())
        return self.text

    # 8. Remove punctuation (. ? ! become newlines so duplicate sentences can be found later)
    def remove_punctuation(self):
        self.text = re.sub(r"[.?!]+", "\n", self.text)
        other = "".join(c for c in string.punctuation if c not in ".?!")
        self.text = self.text.translate(str.maketrans("", "", other))
        return self.text

    # 9. Remove extra whitespace
    def remove_extra_whitespace(self):
        lines = [re.sub(r"\s+", " ", line).strip() for line in self.text.split("\n")]
        self.text = "\n".join(line for line in lines if line)
        return self.text

    # 10. Remove duplicate content
    def remove_duplicate_content(self):
        unique = []
        for sentence in self.text.split("\n"):
            if sentence and sentence not in unique:
                unique.append(sentence)
        self.text = " ".join(unique)
        return self.text

    # 11. Tokenization
    def tokenization(self):
        try:
            from nltk.tokenize import word_tokenize
            self.tokens = word_tokenize(self.text)
        except Exception:
            self.tokens = self.text.split()
        return self.tokens

    # 12. Lemmatization / Stemming
    # method: "lemma" (spaCy) | "nltk_lemma" | "stem" | "snowball" | "lancaster"
    def lemmatization_or_stemming(self, method="lemma"):
        if not self.tokens:
            self.tokenization()

        if method == "lemma":
            import spacy
            nlp = spacy.load("en_core_web_sm")
            doc = nlp(" ".join(self.tokens))
            self.tokens = [t.lemma_ for t in doc if not t.is_space]

        elif method == "nltk_lemma":
            import nltk
            from nltk.stem import WordNetLemmatizer
            lemmatizer = WordNetLemmatizer()
            pos_map = {"J": "a", "V": "v", "N": "n", "R": "r"}
            self.tokens = [lemmatizer.lemmatize(w, pos_map.get(tag[0], "n"))
                           for w, tag in nltk.pos_tag(self.tokens)]

        elif method in ("stem", "snowball", "lancaster"):
            from nltk.stem import PorterStemmer, SnowballStemmer, LancasterStemmer
            stemmer = {"stem": PorterStemmer(),
                       "snowball": SnowballStemmer("english"),
                       "lancaster": LancasterStemmer()}[method]
            self.tokens = [stemmer.stem(w) for w in self.tokens]

        else:
            raise ValueError("method must be: lemma, nltk_lemma, stem, snowball, lancaster")
        return self.tokens

    # 13. Final cleaned text
    def final_response(self, steps=None, normalize="lemma"):
        default = {
            "text_extraction": True,
            "remove_html_tags": True,
            "remove_urls": True,
            "to_lowercase": True,
            "expand_contractions": True,
            "remove_emojis": True,
            "correct_spelling": True,
            "remove_punctuation": True,
            "remove_extra_whitespace": True,
            "remove_duplicate_content": True,
        }
        if steps:
            default.update(steps)

        for name, enabled in default.items():
            if enabled:
                getattr(self, name)()

        self.tokenization()
        if normalize:
            self.lemmatization_or_stemming(normalize)
        return " ".join(self.tokens)

    def run_interactive(self):
        questions = {
            "remove_html_tags": "Remove HTML tags?",
            "remove_urls": "Remove URLs?",
            "to_lowercase": "Convert to lowercase?",
            "expand_contractions": "Expand contractions?",
            "remove_emojis": "Remove emojis?",
            "correct_spelling": "Correct spelling?",
            "remove_punctuation": "Remove punctuation?",
            "remove_extra_whitespace": "Remove extra whitespace?",
            "remove_duplicate_content": "Remove duplicate content?",
        }
        steps = {"text_extraction": True}
        for key, q in questions.items():
            steps[key] = input(f"{q} (y/n): ").strip().lower() == "y"

        choice = input("lemma / nltk_lemma / stem / snowball / lancaster / none: ").strip().lower()
        return self.final_response(steps, None if choice in ("", "none") else choice)


if __name__ == "__main__":
    obj = TextNormalization(input("Enter text or file path: ").strip())
    print(obj.run_interactive())