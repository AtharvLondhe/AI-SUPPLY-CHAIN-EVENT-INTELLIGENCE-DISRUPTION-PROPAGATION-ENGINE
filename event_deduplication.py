# Sabse pehle check karenge ki RawEventText column mein koi description exactly repeat toh nahi ho rahi.


import pandas as pd
from pathlib import Path

# Load Events Dataset
BASE_DIR = Path(__file__).resolve().parent
df = pd.read_csv(BASE_DIR / "events.csv")

print("Total Events:", len(df))

# Identify Exact Duplicate Event Descriptions
duplicates = df[
    df.duplicated(subset=["RawEventText"], keep=False)
]

print("\nExact Duplicate Analysis:")
print("Total Duplicate Records:", len(duplicates))

print("\nDuplicate Event Descriptions:")

if len(duplicates) > 0:
    print(
        duplicates[["EventID", "RawEventText"]]
        .sort_values("RawEventText")
        .to_string(index=False)
    )
else:
    print("No exact duplicate descriptions found.")




#Ab hum calculate karenge ki 88 duplicate records kitne unique repeated descriptions se belong karte hain.
# Count Unique Duplicate Groups

duplicate_groups = (
    df[df.duplicated(subset=["RawEventText"], keep=False)]
    ["RawEventText"]
    .value_counts()
)

print("\nDuplicate Group Analysis:")
print("Total Duplicate Groups:", len(duplicate_groups))

print("\nRepeated Description Counts:")
print(duplicate_groups.to_string())



# NLP system different wording wale similar event descriptions ko identify kar sake.

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Remove exact duplicate descriptions for this comparison
unique_texts = df["RawEventText"].drop_duplicates().dropna().tolist()

# Convert text into TF-IDF vectors
vectorizer = TfidfVectorizer(stop_words="english")
tfidf_matrix = vectorizer.fit_transform(unique_texts)

# Calculate similarity
similarity_matrix = cosine_similarity(tfidf_matrix)

print("\nSimilar Event Description Analysis:")

threshold = 0.75
similar_pairs = []

for i in range(len(unique_texts)):
    for j in range(i + 1, len(unique_texts)):
        score = similarity_matrix[i][j]

        if score >= threshold:
            similar_pairs.append({
                "Event 1": unique_texts[i],
                "Event 2": unique_texts[j],
                "Similarity": round(score, 3)
            })

print("Similarity Threshold:", threshold)
print("Similar Pairs Found:", len(similar_pairs))
print("\nTotal Unique Event Descriptions:", len(unique_texts))
print("Total Similar Pairs:", len(similar_pairs))
input("\nPress Enter to close...")

for pair in similar_pairs:
    print("\nEvent 1:", pair["Event 1"])
    print("Event 2:", pair["Event 2"])
    print("Similarity:", pair["Similarity"])






# Corrected Location-Aware Event Similarity

unique_events = df[
    ["EventID", "RawEventText", "City"]
].dropna().drop_duplicates()

texts = unique_events["RawEventText"].tolist()
cities = unique_events["City"].tolist()
event_ids = unique_events["EventID"].tolist()

vectorizer = TfidfVectorizer(stop_words="english")
matrix = vectorizer.fit_transform(texts)

similarity_matrix = cosine_similarity(matrix)

same_location_pairs = []
different_location_pairs = []

threshold = 0.75

for i in range(len(texts)):
    for j in range(i + 1, len(texts)):

        score = similarity_matrix[i][j]

        if score >= threshold:

            result = {
                "Event ID 1": event_ids[i],
                "Event ID 2": event_ids[j],
                "City 1": cities[i],
                "City 2": cities[j],
                "Similarity": round(float(score), 3)
            }

            if cities[i].strip().lower() == cities[j].strip().lower():
                same_location_pairs.append(result)
            else:
                different_location_pairs.append(result)

print("\nCorrected Location-Aware Analysis:")
print("Same Location Pairs:", len(same_location_pairs))
print("Different Location Pairs:", len(different_location_pairs))

print("\nSame Location Examples:")
for pair in same_location_pairs[:5]:
    print(pair)

print("\nDifferent Location Examples:")
for pair in different_location_pairs[:5]:
    print(pair)

# Generate Event Similarity Report

all_pairs = same_location_pairs + different_location_pairs

report = pd.DataFrame(all_pairs)

report["Location Match Status"] = report.apply(
    lambda row: "Same Location"
    if row["City 1"].strip().lower() == row["City 2"].strip().lower()
    else "Different Location",
    axis=1
)

report.to_csv(
    BASE_DIR / "event_similarity_report.csv",
    index=False
)

print("\nEvent Similarity Report Generated Successfully!")
print("Total Similar Pairs:", len(report))
print("Report saved as: event_similarity_report.csv")

input("\nPress Enter to close...")
