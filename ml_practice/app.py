import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import pickle
import streamlit as st
import numpy as np

with open("classifier.pkl", "rb") as model_file:
    model = pickle.load(model_file)

st.title("Iris Species Classifier")
st.write("Enter the flower measurements to classify the species.")

sepal_length = st.slider("Sepal length (cm)", min_value=4.0, max_value=8.0, step=0.1)
sepal_width = st.slider("Sepal width (cm)", min_value=2.0, max_value=5.0, step=0.1)
petal_length = st.slider("Petal length (cm)", min_value=1.0, max_value=7.0, step=0.1)
petal_width = st.slider("Petal width (cm)", min_value=0.1, max_value=2.5, step=0.1)

if st.button("Predict"):
    features = np.array([[sepal_length, sepal_width, petal_length, petal_width]])
    prediction = model.predict(features)
    st.write(f"Predicted Iris Species: {prediction[0]}")
