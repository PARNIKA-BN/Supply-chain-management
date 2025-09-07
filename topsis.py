import numpy as np
import pandas as pd
import mysql.connector
from scipy.spatial.distance import euclidean

# Connect to the database
conn = mysql.connector.connect(
    host='localhost',
    user='your_username',
    password='your_password',
    database='your_database'
)

# Fetch data
technical_df = pd.read_sql('SELECT * FROM technical_attributes WHERE buyer_id = 1', conn)
non_technical_df = pd.read_sql('SELECT * FROM non_technical_attributes WHERE buyer_id = 1', conn)

# Merge data
combined_df = pd.concat([technical_df, non_technical_df], ignore_index=True)

# Pivot to create the decision matrix
decision_matrix = combined_df.pivot_table(
    index=['product_id', 'product_name'],
    columns='attribute_name',
    values='attribute_value',
    aggfunc='first'
).reset_index()

# Define Weights
weights_df = non_technical_df[['attribute_name', 'attribute_weight']].drop_duplicates()
weights = weights_df.set_index('attribute_name')['attribute_weight'].to_dict()
technical_attributes = set(technical_df['attribute_name'])
default_weight = 1.0
for attr in technical_attributes:
    if attr not in weights:
        weights[attr] = default_weight
total_weight = sum(weights.values())
weights = {k: v / total_weight for k, v in weights.items()}

# Normalize the Decision Matrix
normalized_matrix = decision_matrix.copy()
for column in decision_matrix.columns:
    if column not in ['product_id', 'product_name']:
        norm = np.sqrt((decision_matrix[column] ** 2).sum())
        normalized_matrix[column] = decision_matrix[column] / norm

# Apply Weights
weighted_normalized_matrix = normalized_matrix.copy()
for column in weights:
    if column not in ['product_id', 'product_name']:
        weighted_normalized_matrix[column] = normalized_matrix[column] * weights[column]

# Determine Ideal and Negative-Ideal Solutions
benefit_criteria = ['Performance', 'Battery Life', 'Durability']
cost_criteria = ['Price', 'Weight', 'Power Consumption']
criteria_type = {}
for attr in decision_matrix.columns:
    if attr in benefit_criteria:
        criteria_type[attr] = 'benefit'
    elif attr in cost_criteria:
        criteria_type[attr] = 'cost'
    else:
        criteria_type[attr] = 'benefit'
ideal_solution = {}
negative_ideal_solution = {}
for column in weights:
    if criteria_type[column] == 'benefit':
        ideal_solution[column] = weighted_normalized_matrix[column].max()
        negative_ideal_solution[column] = weighted_normalized_matrix[column].min()
    else:
        ideal_solution[column] = weighted_normalized_matrix[column].min()
        negative_ideal_solution[column] = weighted_normalized_matrix[column].max()

# Calculate Distances
distances = {'positive': [], 'negative': []}
for i, row in weighted_normalized_matrix.iterrows():
    product_values = row[weights.keys()].values.astype(float)
    positive_distance = euclidean(product_values, np.array([ideal_solution[col] for col in weights]))
    negative_distance = euclidean(product_values, np.array([negative_ideal_solution[col] for col in weights]))
    distances['positive'].append(positive_distance)
    distances['negative'].append(negative_distance)

# Calculate Relative Closeness
relative_closeness = []
for pos, neg in zip(distances['positive'], distances['negative']):
    closeness = neg / (pos + neg)
    relative_closeness.append(closeness)
weighted_normalized_matrix['Closeness'] = relative_closeness

# Rank Products
weighted_normalized_matrix['Rank'] = weighted_normalized_matrix['Closeness'].rank(ascending=False)
final_ranking = decision_matrix[['product_id', 'product_name']].merge(
    weighted_normalized_matrix[['product_id', 'Closeness', 'Rank']],
    on='product_id'
)
final_ranking.sort_values('Rank', inplace=True)
print(final_ranking[['product_id', 'product_name', 'Closeness', 'Rank']])

# Close database connection
conn.close()
