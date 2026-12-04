
import spacy

# Load English NLP model
nlp = spacy.load("en_core_web_sm")

# Sample supply chain event
text = "Heavy flooding disrupted an electronics manufacturing facility in Chennai."

# Process the text
doc = nlp(text)

# Print tokens
print("Tokens:")
for token in doc:
    print(token.text)
