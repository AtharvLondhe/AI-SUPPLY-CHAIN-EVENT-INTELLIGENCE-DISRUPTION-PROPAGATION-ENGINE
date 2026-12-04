
import pandas as pd

# Sample training dataset
data = {
    "EventText": [
        "Heavy flooding disrupted factory operations",
        "Earthquake damaged manufacturing facilities",
        "Cyclone affected electronic production",
        "Shipment delayed during transportation",
        "Truck delivery delayed due to road blockage",
        "Cargo transport disrupted due to bad weather",
        "Supplier stopped component deliveries",
        "Supplier failed to provide raw materials",
        "Component shortage reported by supplier",
        "Factory production line stopped",
        "Manufacturing equipment failure halted production",
        "Production capacity reduced due to machine breakdown",
        "Government announced new trade restrictions",
        "International sanctions affected electronic imports",
        "New export restrictions announced by government"
    ],

    "EventCategory": [
        "Natural Disaster",
        "Natural Disaster",
        "Natural Disaster",
        "Transportation Disruption",
        "Transportation Disruption",
        "Transportation Disruption",
        "Supplier Disruption",
        "Supplier Disruption",
        "Supplier Disruption",
        "Production Disruption",
        "Production Disruption",
        "Production Disruption",
        "Geopolitical Event",
        "Geopolitical Event",
        "Geopolitical Event"
    ]
}

# Create DataFrame
df = pd.DataFrame(data)

# Display dataset
print("Training Dataset:")
print(df)

# Check category distribution
print("\nCategory Distribution:")
print(df["EventCategory"].value_counts())

# Save dataset
df.to_csv("event_training_data.csv", index=False)

print("\nTraining dataset saved successfully!")





from sklearn.feature_extraction.text import TfidfVectorizer


from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report


# Train-Test Split

X_train_text, X_test_text, y_train, y_test = train_test_split(
    df["EventText"],
    df["EventCategory"],
    test_size=0.4,
    random_state=42,
    stratify=df["EventCategory"]
)

# TF-IDF Transformation

vectorizer = TfidfVectorizer()

X_train = vectorizer.fit_transform(X_train_text)
X_test = vectorizer.transform(X_test_text)

print("\nTraining Records:", len(X_train_text))
print("Testing Records:", len(X_test_text))





from sklearn.linear_model import LogisticRegression

# Create Logistic Regression model

model = LogisticRegression(max_iter=1000)

# Train model

model.fit(X_train, y_train)

print("\nModel Training Successful!")

# Model Evaluation

y_pred = model.predict(X_test)

print("\nAccuracy:", accuracy_score(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

print("\nModel Training Successful!")

# Test prediction
test_event = [
    "Heavy rain disrupted manufacturing operations"
]

# Convert test text using existing vectorizer
test_vector = vectorizer.transform(test_event)

# Predict event category
prediction = model.predict(test_vector)

print("\nTest Event:", test_event[0])
print("Predicted Category:", prediction[0])




test_events = [
    "Earthquake damaged an electronics factory",
    "Shipment delayed due to road blockage",
    "Supplier failed to deliver components",
    "Manufacturing machine breakdown stopped production",
    "Government announced new export restrictions"
]

print("\nMultiple Event Predictions:")

for event in test_events:
    event_vector = vectorizer.transform([event])
    prediction = model.predict(event_vector)

    print("\nEvent:", event)
    print("Predicted Category:", prediction[0])



