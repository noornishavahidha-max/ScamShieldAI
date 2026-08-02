import pickle

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB

messages = []
labels = []

# Read the UCI SMS Spam Collection dataset
with open("SMSSpamCollection", "r", encoding="utf-8") as file:
    for line in file:
        parts = line.strip().split("\t", 1)
        if len(parts) == 2:
            label, message = parts
            messages.append(message)
            labels.append(label)

# Convert text to numbers
vectorizer = CountVectorizer(stop_words="english")
X = vectorizer.fit_transform(messages)

# Train the model
model = MultinomialNB()
model.fit(X, labels)

# Save the trained model
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

with open("vectorizer.pkl", "wb") as f:
    pickle.dump(vectorizer, f)

print("✅ Model trained successfully on", len(messages), "messages!")