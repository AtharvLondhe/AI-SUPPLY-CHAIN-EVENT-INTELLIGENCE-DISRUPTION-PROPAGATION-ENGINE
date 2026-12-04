print("NEW NER CODE RUNNING")

import spacy

# Load English NLP model
nlp = spacy.load("en_core_web_sm")

# Sample supply chain event
text = """
Apple supplier reported a production disruption in Chennai.
Samsung factory in Noida faced a transportation delay.
Heavy flooding affected a manufacturing facility in Tokyo.
"""

# Process text
doc = nlp(text)

# Extract named entities
print("Named Entities:")

for ent in doc.ents:
    print(ent.text, "---->", ent.label_)


