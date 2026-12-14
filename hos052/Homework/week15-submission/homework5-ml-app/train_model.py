# train_model.py
# Train a simple Student Performance Prediction model and save it to model.pkl

import numpy as np
import joblib
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

# Fix the random seed so the result is the same every time
rng = np.random.default_rng(42)

# Create a synthetic dataset of 500 students
n_students = 500
study_hours = rng.uniform(0, 10, n_students)        # study hours per day
attendance = rng.uniform(40, 100, n_students)       # attendance percentage
previous_score = rng.uniform(30, 100, n_students)   # previous exam score

# The final score depends on the three features plus some random noise
noise = rng.normal(0, 4, n_students)
final_score = (
    0.3 * previous_score
    + 0.35 * attendance
    + 3.0 * study_hours
    + 5
    + noise
)
final_score = np.clip(final_score, 0, 100)

# Build the feature table (X) and the target values (y)
X = np.column_stack([study_hours, attendance, previous_score])
y = final_score

# Split the data: 80 percent for training, 20 percent for testing
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train a Linear Regression model
model = LinearRegression()
model.fit(X_train, y_train)

# Evaluate the model on the test data
predictions = model.predict(X_test)
print("Model trained successfully.")
print("Mean absolute error: {:.2f}".format(mean_absolute_error(y_test, predictions)))
print("R2 score: {:.3f}".format(r2_score(y_test, predictions)))

# Save the trained model to a file
joblib.dump(model, "model.pkl")
print("Model saved to model.pkl")