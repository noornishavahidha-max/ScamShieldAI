import pickle

model = pickle.load(open("model.pkl", "rb"))
vectorizer = pickle.load(open("vectorizer.pkl", "rb"))

while True:
    msg = input("Enter message: ")
    X = vectorizer.transform([msg])
    print("Prediction:", model.predict(X)[0])