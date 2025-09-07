import numpy as np

# Stage I: Evaluation of Buyer Preference Attributes
def stage_1_evaluation(supplier_scores, threshold):
    """
    Filters suppliers based on buyer preference attributes.
    Parameters:
    - supplier_scores: numpy array, scores of suppliers on preference attributes.
    - threshold: float, minimum score required to qualify.
    Returns:
    - qualified_suppliers: list of supplier indices that meet the threshold.
    """
    total_scores = np.sum(supplier_scores, axis=1)
    qualified_suppliers = [i for i, score in enumerate(total_scores) if score >= threshold]
    return qualified_suppliers, total_scores

# Stage II: Evaluation of Technical Attributes
def stage_2_evaluation(supplier_data, buyer_requirements):
    """
    Evaluates suppliers on technical attributes using binary encoding.
    Parameters:
    - supplier_data: numpy array (m x n), technical data of suppliers.
    - buyer_requirements: list, technical requirements of the buyer.
    Returns:
    - binary_scores: numpy array, binary matrix for technical attribute matching.
    """
    binary_scores = np.array([[1 if supplier_attr == buyer_attr else 0 
                               for supplier_attr, buyer_attr in zip(supplier, buyer_requirements)] 
                              for supplier in supplier_data])
    return binary_scores

# Stage III: Evaluation of Non-Technical Attributes Using TOPSIS
def topsis(decision_matrix, weights, benefit_attributes):
    """
    Perform TOPSIS method for supplier selection.
    Parameters:
    - decision_matrix: numpy array (m x n), scores for non-technical attributes.
    - weights: list, weights for each attribute.
    - benefit_attributes: list, indices of benefit attributes (0-indexed).
    Returns:
    - closeness_scores: list, TOPSIS scores for each supplier.
    """
    norm_matrix = decision_matrix / np.sqrt(np.sum(np.square(decision_matrix), axis=0))
    weighted_matrix = norm_matrix * weights
    ideal_solution = np.max(weighted_matrix, axis=0) * (np.array(benefit_attributes) == 1) + \
                     np.min(weighted_matrix, axis=0) * (np.array(benefit_attributes) == 0)
    negative_ideal_solution = np.min(weighted_matrix, axis=0) * (np.array(benefit_attributes) == 1) + \
                              np.max(weighted_matrix, axis=0) * (np.array(benefit_attributes) == 0)
    s_plus = np.sqrt(np.sum(np.square(weighted_matrix - ideal_solution), axis=1))
    s_minus = np.sqrt(np.sum(np.square(weighted_matrix - negative_ideal_solution), axis=1))
    closeness_scores = s_minus / (s_plus + s_minus)
    return closeness_scores

# Example Usage
if __name__ == "__main__":
    # Stage I: Buyer Preference Attributes
    supplier_scores = np.array([
        [8, 7, 9],  # Supplier 1
        [6, 5, 7],  # Supplier 2
        [9, 8, 9],  # Supplier 3
        [5, 4, 6],  # Supplier 4
        [7, 6, 8],  # Supplier 5
        [4, 3, 5]   # Supplier 6
    ])
    threshold = 20
    qualified_suppliers, total_scores = stage_1_evaluation(supplier_scores, threshold)
    print("Qualified Suppliers After Stage I:", qualified_suppliers)

    # Stage II: Technical Attributes
    supplier_data = np.array([
        [0.79, 33.00, 'HB'],  # Supplier 1
        [0.77, 33.02, 'HB'],  # Supplier 2
        [0.79, 33.00, 'HB'],  # Supplier 3
        [0.77, 33.01, 'HB'],  # Supplier 4
        [0.79, 33.50, 'HB']   # Supplier 5
    ])
    buyer_requirements = [0.79, 33.00, 'HB']
    binary_scores = stage_2_evaluation(supplier_data, buyer_requirements)
    print("Binary Scores After Stage II:\n", binary_scores)

    # Stage III: Non-Technical Attributes (TOPSIS)
    decision_matrix = np.array([
        [1, 4, 3, 3],  # Supplier 1
        [2, 2, 3, 5],  # Supplier 2
        [3, 3, 3, 3],  # Supplier 3
        [4, 2, 2, 2]   # Supplier 4
    ])
    weights = np.array([0.10, 0.30, 0.30, 0.30])
    benefit_attributes = [0, 0, 1, 0]
    closeness_scores = topsis(decision_matrix, weights, benefit_attributes)
    print("TOPSIS Scores After Stage III:", closeness_scores)

    best_supplier = np.argmax(closeness_scores) + 1
    print(f"Best Supplier: Supplier {best_supplier}")
