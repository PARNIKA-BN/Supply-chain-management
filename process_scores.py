import sys
import json

def process_scores(vendor_scores):
    filtered_vendors = []
    for vendor in vendor_scores:
        vendor_id = vendor['vendor_id']
        score = vendor['score']
        total = vendor['total']
        
        if score >= (total - 1):
            filtered_vendors.append(vendor_id)
    
    return filtered_vendors

if __name__ == "__main__":
    input_data = json.loads(sys.argv[1])
    result = process_scores(input_data)
    print(json.dumps(result))
