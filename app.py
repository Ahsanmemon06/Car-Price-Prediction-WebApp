import joblib
import numpy as np
import pandas as pd
from flask import Flask, render_template, request

# Initialize Flask application
app = Flask(__name__)

# Load the trained Voting Regressor model
model = joblib.load('car_price_model.pkl')

# Load dataset to extract unique car names dynamically
df_dataset = pd.read_csv('Car Price Prediction dataset.csv')
df_dataset.drop_duplicates(inplace=True)
car_names_list = sorted(df_dataset['name'].unique().tolist())


@app.route('/')
def home():
  return render_template('index.html', car_names=car_names_list)


@app.route('/predict', methods=['POST'])
def predict():
  try:
    # 1. Get raw input values from the HTML form
    car_name = request.form['name']  # e.g., "Maruti Swift VXI"
    year = float(request.form['year'])
    km_driven = float(request.form['km_driven'])
    fuel = request.form['fuel']
    seller_type = request.form['seller_type']
    transmission = request.form['transmission']
    owner = request.form['owner']

    # Extract brand and model from car_name
    brand = car_name.split()[0] if len(car_name.split()) > 0 else 'Maruti'
    model_name = (
        ' '.join(car_name.split()[:2]) if len(car_name.split()) > 1 else brand
    )

    # 2. Create a base dictionary for user inputs
    input_data = {
        'year': [year],
        'km_driven': [km_driven],
        'transmission': [1 if transmission == 'Manual' else 0],
        'owner': [
            0
            if owner == 'First Owner'
            else (
                1
                if owner == 'Second Owner'
                else (2 if owner == 'Third Owner' else 3)
            )
        ],
        'fuel_Diesel': [1 if fuel == 'Diesel' else 0],
        'fuel_Electric': [1 if fuel == 'Electric' else 0],
        'fuel_LPG': [1 if fuel == 'LPG' else 0],
        'fuel_Petrol': [1 if fuel == 'Petrol' else 0],
        'seller_type_Individual': [1 if seller_type == 'Individual' else 0],
        'seller_type_Trustmark Dealer': [
            1 if seller_type == 'Trustmark Dealer' else 0
        ],
    }

    df_input = pd.DataFrame(input_data)

    # 3. Add brand and model columns dynamically and handle dummy variables
    brand_col = f'brand_{brand}'
    model_col = f'model_{model_name}'

    model_features = model.feature_names_in_
    df_final = pd.DataFrame(0, index=[0], columns=model_features)

    for col in df_input.columns:
      if col in df_final.columns:
        df_final[col] = df_input[col]

    if brand_col in df_final.columns:
      df_final[brand_col] = 1
    if model_col in df_final.columns:
      df_final[model_col] = 1

    if 'year' in df_final.columns:
      df_final['year'] = year
    if 'km_driven' in df_final.columns:
      df_final['km_driven'] = km_driven
    if 'transmission' in df_final.columns:
      df_final['transmission'] = (
          1 if transmission == 'Manual' else 0
      )

    # 4. Predict the car price
    prediction = model.predict(df_final)[0]
    output = round(prediction, 2)

    return render_template(
        'index.html',
        car_names=car_names_list,
        prediction_raw=output,
        prediction_text=f'Estimated Car Price: PKR {output:,}',
    )

  except Exception as e:
    return render_template(
        'index.html', car_names=car_names_list, prediction_text=f'Error: {str(e)}'
    )


if __name__ == '__main__':
  app.run(debug=True)