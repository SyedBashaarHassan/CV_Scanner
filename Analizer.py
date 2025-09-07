import re
import spacy

nlp = spacy.load("en_core_web_sm")

class Analyzer:
    def __init__(self, text):
        self.text = text.lower()

    def extract_email(self):
        match = re.findall(r'\S+@\S+', self.text)
        return match[0] if match else "Not found"

    def extract_skills(self):
        """
        Instead of hardcoding, just return words – recruiter defines required skills.
        """
        words = set(self.text.split())
        return list(words) if words else ["Not found"]

    def extract_experience(self):
        """
        Extracts numeric years of experience.
        Supports '5 years', '3+ years', 'ten years' (basic word-to-num map).
        """
        matches = re.findall(r'(\d+)\+?\s+years?', self.text)
        if matches:
            return int(matches[0])

        # Word-to-number mapping (basic)
        words_to_nums = {
            "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
            "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10
        }
        for word, num in words_to_nums.items():
            if f"{word} year" in self.text:
                return num

        return 0

    def extract_tools(self):
        """
        Extract potential tools (heuristic: capitalized words, acronyms).
        """
        doc = nlp(self.text)
        tools = [ent.text.lower() for ent in doc.ents if ent.label_ in ["ORG", "PRODUCT"]]
        return list(set(tools)) if tools else ["Not found"]

    def extract_degrees(self):
        """
        Extracts common degree keywords.
        """
        degree_patterns = [
            "bachelor", "master", "phd", "mba",
            "bsc", "msc", "bs", "ms", "m.eng", "b.eng"
        ]
        found = [deg for deg in degree_patterns if deg in self.text]
        return list(set(found)) if found else ["Not found"]
