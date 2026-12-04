import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

# Load Actual Events Dataset

df = pd.read_csv("events.csv")

# Select Input and Target

X = df["RawEventText"].fillna("")
y = df["EventType"]

# Train-Test Split

X_train_text, X_test_text, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# TF-IDF Transformation

vectorizer = TfidfVectorizer()

X_train = vectorizer.fit_transform(X_train_text)
X_test = vectorizer.transform(X_test_text)

# Train Model

model = LogisticRegression(max_iter=1000)

model.fit(X_train, y_train)

print("Model Training Successful!")

# Model Evaluation


# Model Evaluation

y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)

print("\n========== EVENT CLASSIFICATION EVALUATION ==========")

print("Total Test Records:", len(y_test))
print("Correct Predictions:", (y_test == y_pred).sum())
print("Incorrect Predictions:", (y_test != y_pred).sum())

print("\nAccuracy:", round(accuracy, 4))

print("\nClassification Report:")

print(classification_report(
    y_test,
    y_pred,
    zero_division=0
))

# Save actual and predicted results

evaluation_df = pd.DataFrame({
    "Actual_EventType": y_test.values,
    "Predicted_EventType": y_pred
})

evaluation_df.to_csv(
    "event_classification_evaluation.csv",
    index=False
)

print("\nEvaluation report saved successfully!")





# Test New Supply Chain Events

new_events = [
    "A major cyber attack disrupted supplier operations",
    "Heavy rainfall caused flooding near the shipping port",
    "Workers stopped production due to labor disputes",
    "Electricity failure interrupted factory operations",
    "Government introduced new import regulations"
]

print("\nNew Event Predictions:")

for event in new_events:
    event_vector = vectorizer.transform([event])
    prediction = model.predict(event_vector)

    print("\nEvent:", event)
    print("Predicted Event Type:", prediction[0])