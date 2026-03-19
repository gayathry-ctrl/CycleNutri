# irregularity_classifier.py - Rule-based classification logic

def classify_irregularity(cycle_length, cycle_variation):
    """
    Rule-based irregularity classification
    
    Parameters:
    - cycle_length: int (21-50 days)
    - cycle_variation: int (0-15 days)
    
    Returns:
    - str: 'Regular', 'Mildly Irregular', or 'Highly Irregular'
    """
    
    if 25 <= cycle_length <= 32 and cycle_variation <= 3:
        return 'Regular'
    elif (33 <= cycle_length <= 38 and cycle_variation <= 7) or \
         (25 <= cycle_length <= 32 and 4 <= cycle_variation <= 7):
        return 'Mildly Irregular'
    else:
        return 'Highly Irregular'


def calculate_regularity_score(cycle_length, cycle_variation):
    """
    Calculate regularity score (0-100, higher = more regular)
    
    Parameters:
    - cycle_length: int
    - cycle_variation: int
    
    Returns:
    - int: Score from 0-100
    """
    score = 100
    
    # Penalize deviation from ideal (28 days)
    length_deviation = abs(cycle_length - 28)
    score -= min(30, length_deviation * 3)
    
    # Penalize variation
    score -= min(40, cycle_variation * 5)
    
    return max(0, min(100, score))


def get_classification_explanation(cycle_length, cycle_variation, classification):
    """
    Generate explanation text for classification
    
    Parameters:
    - cycle_length: int
    - cycle_variation: int
    - classification: str
    
    Returns:
    - str: Human-readable explanation
    """
    
    explanations = {
        'Regular': f"Your cycle is regular with an average length of {cycle_length} days and only {cycle_variation} days variation. This indicates a healthy, predictable cycle pattern.",
        
        'Mildly Irregular': f"Your cycle shows mild irregularity with {cycle_length} days average length and {cycle_variation} days variation. Minor irregularities are common and can be influenced by stress, lifestyle, or hormonal fluctuations.",
        
        'Highly Irregular': f"Your cycle shows significant irregularity with {cycle_length} days average length and {cycle_variation} days variation. Significant irregularity may indicate hormonal imbalances or other health factors. Consider consulting a healthcare provider."
    }
    
    return explanations.get(classification, "Classification unavailable.")