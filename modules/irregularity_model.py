import os
import pickle

import pandas as pd

from modules.irregularity_classifier import classify_irregularity, calculate_regularity_score


class IrregularityPredictor:
    def __init__(self):
        self.model = None
        self.load_model()

    def load_model(self):
        model_path = 'ml_training/model.pkl'
        if not os.path.exists(model_path):
            raise FileNotFoundError('Model not found! Run train_model.py first.')

        with open(model_path, 'rb') as f:
            self.model = pickle.load(f)

    def _build_input_frame(self, cycle_length, cycle_variation, symptom_score, lifestyle_score, age, bmi):
        normalized_symptom = (symptom_score / 48) * 10
        return pd.DataFrame([{
            'cycle_length': cycle_length,
            'cycle_variation': cycle_variation,
            'symptom_score': normalized_symptom,
            'lifestyle_score': lifestyle_score,
            'age': age,
            'bmi': bmi
        }])

    def _heuristic_floor(self, cycle_length, cycle_variation):
        if cycle_variation >= 9 or cycle_length < 24 or cycle_length > 38:
            return 'Highly Irregular'
        if cycle_variation >= 5 or cycle_length < 25 or cycle_length > 32:
            return 'Mildly Irregular'
        return 'Regular'

    def _finalize_prediction(self, ml_prediction, confidence, cycle_length, cycle_variation, symptom_score, lifestyle_score):
        regularity_score = calculate_regularity_score(cycle_length, cycle_variation)
        heuristic = self._heuristic_floor(cycle_length, cycle_variation)
        result = ml_prediction

        order = {'Regular': 0, 'Mildly Irregular': 1, 'Highly Irregular': 2}

        if confidence < 75:
            result = heuristic
        else:
            result = max([ml_prediction, heuristic], key=lambda item: order[item])

        status_map = {
            'Regular': 'Stable cycle pattern',
            'Mildly Irregular': 'Cycle variation detected',
            'Highly Irregular': 'Irregular cycle pattern'
        }

        explanation_parts = [f'Cycle length is {cycle_length} days with {cycle_variation} days of variation.']

        if result == 'Regular':
            explanation_parts.append('Your recent inputs suggest a stable pattern overall.')
        elif result == 'Mildly Irregular':
            explanation_parts.append('Your cycle shows moderate variation, so it should be monitored over the next few cycles.')
        else:
            explanation_parts.append('Your cycle shows stronger irregularity signals and should be tracked closely.')

        if symptom_score >= 24:
            explanation_parts.append('Symptoms were high this cycle.')
        elif symptom_score >= 10:
            explanation_parts.append('Symptoms were present at a moderate level this cycle.')

        if lifestyle_score < 45:
            explanation_parts.append('Lifestyle inputs suggest stress, sleep, hydration, or activity may be contributing factors.')
        elif lifestyle_score >= 70:
            explanation_parts.append('Lifestyle inputs look supportive overall.')

        explanation_parts.append('Keep logging upcoming cycles to improve reliability.')
        return result, status_map[result], regularity_score, ' '.join(explanation_parts)

    def predict(self, cycle_length, cycle_variation, symptom_score, lifestyle_score, age, bmi):
        input_data = self._build_input_frame(
            cycle_length,
            cycle_variation,
            symptom_score,
            lifestyle_score,
            age,
            bmi
        )

        ml_prediction = self.model.predict(input_data)[0]
        probabilities = self.model.predict_proba(input_data)[0]
        confidence = float(max(probabilities) * 100)

        result, status_text, regularity_score, explanation = self._finalize_prediction(
            ml_prediction,
            confidence,
            cycle_length,
            cycle_variation,
            symptom_score,
            lifestyle_score
        )

        return {
            'result': result,
            'status_text': status_text,
            'explanation': explanation,
            'regularity_score': regularity_score,
            'features_used': {
                'cycle_length': cycle_length,
                'cycle_variation': cycle_variation,
                'symptom_score': symptom_score,
                'lifestyle_score': lifestyle_score,
                'age': age,
                'bmi': bmi
            }
        }


_predictor = None


def get_predictor():
    global _predictor
    if _predictor is None:
        _predictor = IrregularityPredictor()
    return _predictor


def predict_irregularity(cycle_length, cycle_variation, symptom_score, lifestyle_score, age, bmi):
    predictor = get_predictor()
    return predictor.predict(cycle_length, cycle_variation, symptom_score, lifestyle_score, age, bmi)
