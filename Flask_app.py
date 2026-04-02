from flask import Flask, render_template, send_file
import pandas as pd
import numpy as np
from math import radians, sin, cos, sqrt, atan2

app = Flask(__name__)

# File paths
INCIDENT_FILE = "C:\\Users\\sk225038\\Desktop\\MCI_Analysis\\Incident_location.xlsx"
AMBULANCE_FILE = "C:\\Users\\sk225038\\Desktop\\MCI_Analysis\\Ambulance_location.xlsx"


# 🔹 Haversine Distance Function (in KM)
def haversine(lat1, lon1, lat2, lon2):
    R = 6371  # Earth radius in km

    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    return R * c


# 🔹 Main Processing Function
def process_data():
    incident_df = pd.read_excel(INCIDENT_FILE)
    ambulance_df = pd.read_excel(AMBULANCE_FILE)

    results = []

    for idx, incident in incident_df.iterrows():
        distances = []

        for jdx, amb in ambulance_df.iterrows():
            dist = haversine(
                incident['Latitude'], incident['Longitude'],
                amb['Latitude'], amb['Longitude']
            )

            distances.append({
                'Base_Name': amb['Base Location'],
                'Latitude': amb['Latitude'],
                'Longitude': amb['Longitude'],
                'Type': amb['Amby Type'],
                'Distance': dist
            })

        # Sort by distance
        distances = sorted(distances, key=lambda x: x['Distance'])

        # Get top 2 nearest
        nearest1 = distances[0]
        nearest2 = distances[1]

        results.append({
            "S.No": idx + 1,
            "Incident Location": incident['Incident_Location'],
            "Incident Latitude": incident['Latitude'],
            "Incident Longitude": incident['Longitude'],

            "Nearby Ambulance 1": f"{nearest1['Base_Name']} ({nearest1['Type']})",
            "Ambulance 1 Latitude": nearest1['Latitude'],
            "Ambulance 1 Longitude": nearest1['Longitude'],

            "Nearby Ambulance 2": f"{nearest2['Base_Name']} ({nearest2['Type']})",
            "Ambulance 2 Latitude": nearest2['Latitude'],
            "Ambulance 2 Longitude": nearest2['Longitude']
        })

    result_df = pd.DataFrame(results)
    result_df.to_excel("output.xlsx", index=False)

    return result_df


# 🔹 Home Route (Display Table)
@app.route('/')
def index():
    df = process_data()
    return render_template('index.html', tables=[df.to_html(classes='data-table', index=False)])


# 🔹 Download Route
@app.route('/download')
def download():
    return send_file("output.xlsx", as_attachment=True)


#if __name__ == '__main__':
 #   app.run(debug=True)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)