import pandas as pd

# Load Events Dataset

df = pd.read_csv("events.csv")

# Display Event Text

print("Total Events:", len(df))

print("\nSample Event Texts:")

for text in df["RawEventText"].head(10):
    print("\n", text)




# Analyze Existing Severity Labels

print("\nSeverity Distribution:")

print(df["Severity"].value_counts())

# Compare Event Text with Existing Severity

print("\nEvent Text and Severity:")

print(df[["RawEventText", "Severity"]].head(15).to_string(index=False))




# Check Duplicate Event Texts with Different Severity

severity_check = df.groupby("RawEventText")["Severity"].nunique()

conflicts = severity_check[severity_check > 1]

print("\nEvent Texts with Conflicting Severity:")
print("Total conflicting descriptions:", len(conflicts))

if len(conflicts) > 0:
    print("\nConflict Details:")

    print(
        df[df["RawEventText"].isin(conflicts.index)]
        [["RawEventText", "Severity"]]
        .drop_duplicates()
        .to_string(index=False)
    )
# Humein pata chalega ki same event description ke different severity labels kitni baar hain.




import re

# Extract Duration from Event Text

def extract_duration(text):

    pattern = r'\b\d+\s*(?:days?|weeks?|months?|hours?)\b'

    matches = re.findall(pattern, text, flags=re.IGNORECASE)

    return matches


print("\nTemporal Expression Extraction:")

for text in df["RawEventText"].head(15):

    duration = extract_duration(text)

    print("\nEvent:", text)
    print("Duration:", duration if duration else "Not Mentioned")




#Ab hum compare karenge:
# 1. Event text mein duration mentioned hai ya nahi.
# 2. Structured DurationEstimateDays mein duration available hai ya nahi.
# 3. Dono ke beech information gap kitna hai.
print("\nStructured Duration Analysis:")

print("Total Events:", len(df))

print("Missing Duration Estimates:",
      df["DurationEstimateDays"].isna().sum())

print("\nDuration Estimate Summary:")
print(df["DurationEstimateDays"].describe())