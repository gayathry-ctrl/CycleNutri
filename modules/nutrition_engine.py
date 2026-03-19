import pandas as pd
import random

class NutritionEngine:
    def __init__(self):
        self.foods = None
        self.load_food_database()

    def load_food_database(self):
        try:
            self.foods = pd.read_csv('data/food_database.csv')
            print(f"[OK] Loaded {len(self.foods)} foods")
        except Exception as e:
            print(f"[ERROR] Could not load food DB: {e}")
            self.foods = pd.DataFrame()

    def get_meal_plan(self, diet_type, phase, irregularity, symptoms, cravings=None):
        if self.foods is None or self.foods.empty:
            return self._get_default_plan()

        top_symptoms = self._get_top_symptoms(symptoms)

        breakfast = self._get_meal_recommendations('Breakfast', diet_type, phase, irregularity, top_symptoms)
        lunch = self._get_meal_recommendations('Lunch', diet_type, phase, irregularity, top_symptoms)
        dinner = self._get_meal_recommendations('Dinner', diet_type, phase, irregularity, top_symptoms)

        # snacks fallback (your CSV currently mostly breakfast items)
        snacks = self._get_meal_recommendations('Breakfast', diet_type, phase, irregularity, top_symptoms)

        alternatives = self._get_craving_alternatives(cravings)

        return {
            "breakfast": breakfast,
            "lunch": lunch,
            "dinner": dinner,
            "snacks": snacks,
            "alternatives": alternatives
        }

    def _get_top_symptoms(self, symptoms):
        if not symptoms:
            return []
        sorted_symptoms = sorted(symptoms.items(), key=lambda x: x[1], reverse=True)
        return [s[0] for s in sorted_symptoms[:3]]

    def _get_meal_recommendations(self, meal_type, diet_type, phase, irregularity, symptoms):

        df = self.foods.copy()

        # normalize
        df['meal_type'] = df['meal_type'].astype(str).str.lower()
        df['diet_type'] = df['diet_type'].astype(str).str.lower()
        df['phase'] = df['phase'].astype(str).str.lower()

        meal_type = meal_type.lower()
        diet_type = diet_type.lower()
        phase = phase.lower()

        # FIX: if diet = regular → do not filter by diet
        if diet_type == "regular":
            filtered = df[df['meal_type'] == meal_type].copy()
        else:
            filtered = df[
                (df['meal_type'] == meal_type) &
                (df['diet_type'].str.contains(diet_type))
            ].copy()

        # fallback if no rows
        if filtered.empty:
            return [
                {"name": "Banana", "reason": "Energy and potassium"},
                {"name": "Oats", "reason": "Fiber rich"},
                {"name": "Nuts", "reason": "Healthy fats"}
            ]

        # scoring
        def score_row(row):
            score = 0

            if row['phase'] == phase or row['phase'] == 'all':
                score += 10

            if irregularity != "Regular" and str(row['helps_irregularity']).lower() == 'yes':
                score += 10

            if pd.notna(row['helps_symptoms']):
                for s in symptoms:
                    if s.lower().replace('_', ' ') in str(row['helps_symptoms']).lower():
                        score += 5

            score += random.uniform(0, 3)
            return score

        filtered['score'] = filtered.apply(score_row, axis=1)
        filtered = filtered.sort_values('score', ascending=False)

        top = filtered.head(15)
        chosen = top.sample(n=min(3, len(top)))

        results = []
        for _, row in chosen.iterrows():
            results.append({
                "name": row['food_name'],
                "reason": row['description']
            })

        return results

    def _get_craving_alternatives(self, cravings):
        if not cravings:
            return []

        c = cravings.lower()
        alts = []

        if "chocolate" in c:
            alts += ["Dark chocolate", "Cacao nibs"]
        if "sweet" in c:
            alts += ["Fruits", "Dates"]
        if "salt" in c or "chips" in c:
            alts += ["Popcorn", "Roasted chickpeas"]

        if not alts:
            alts += ["Fruits & nuts", "Herbal tea"]

        return alts[:3]

    def _get_default_plan(self):
        return {
            "breakfast": [{"name": "Oats", "reason": "Fiber rich"}],
            "lunch": [],
            "dinner": [],
            "snacks": [],
            "alternatives": []
        }


# singleton
_engine = None

def get_nutrition_engine():
    global _engine
    if _engine is None:
        _engine = NutritionEngine()
    return _engine

def generate_meal_plan(diet_type, phase, irregularity, symptoms, cravings=None):
    engine = get_nutrition_engine()
    return engine.get_meal_plan(diet_type, phase, irregularity, symptoms, cravings)
