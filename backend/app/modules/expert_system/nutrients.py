"""Nutrient knowledge: units, FDA Daily Values, functions, body links and age/sex requirements.

Daily Values : US FDA, 21 CFR 101.9 (adults and children 4+).
Functions    : summarised from the NIH Office of Dietary Supplements fact sheets.
Requirements : Dietary Reference Intakes, National Academies (adults 18+).
"""
ODS = "https://ods.od.nih.gov/factsheets/{}-HealthProfessional/"
FDA_DV = "https://www.fda.gov/food/nutrition-facts-label/daily-value-nutrition-and-supplement-facts-labels"

# id: name, unit, daily value, kind, body parts, function, effect of a long-term shortfall, source
_N = [
 ("kcal", "Energy", "kcal", 2000, "macro", [], "gives the body the energy it uses at rest and in activity", "long-term low energy intake leads to weight loss and tiredness", FDA_DV),
 ("protein", "Protein", "g", 50, "benefit", ["muscles", "bones"], "supplies amino acids used to build, maintain and repair muscle and other tissues", "can cause loss of muscle mass and slower tissue repair", "https://www.ncbi.nlm.nih.gov/books/NBK234922/"),
 ("carbs", "Carbohydrates", "g", 275, "macro", ["brain", "muscles"], "is broken down to glucose, the main fuel for the brain and for working muscles", "very low intake makes the body rely on fat-derived ketones for fuel and can cause tiredness", FDA_DV),
 ("fat", "Fat", "g", 78, "macro", ["brain"], "stores energy, forms cell membranes and helps absorb vitamins A, D, E and K", "very low intake can reduce the absorption of fat-soluble vitamins", FDA_DV),
 ("fiber", "Fiber", "g", 28, "benefit", ["gut", "heart"], "supports regular bowel movement and feeds helpful gut bacteria", "low intake is linked with constipation", FDA_DV),
 ("sugars", "Total sugars", "g", None, "info", [], "is a quick source of energy", "there is no minimum requirement for sugar", FDA_DV),
 ("sat_fat", "Saturated fat", "g", 20, "limit", ["heart"], "is an energy source that dietary guidelines advise limiting", "there is no minimum requirement for saturated fat", FDA_DV),
 ("sodium", "Sodium", "mg", 2300, "limit", ["blood"], "helps control fluid balance and nerve signals, and most people already eat enough", "a shortfall from food is rare", FDA_DV),
 ("calcium", "Calcium", "mg", 1300, "benefit", ["bones", "muscles"], "gives bones and teeth their hardness and lets muscles contract", "reduces bone strength over time", ODS.format("Calcium")),
 ("iron", "Iron", "mg", 18, "benefit", ["blood", "muscles"], "is part of haemoglobin, the protein in red blood cells that carries oxygen", "can lead to iron-deficiency anaemia, with tiredness, weakness and poor concentration", ODS.format("Iron")),
 ("magnesium", "Magnesium", "mg", 420, "benefit", ["muscles", "bones", "heart"], "takes part in muscle and nerve function and in making protein and bone", "early signs can include loss of appetite, tiredness and weakness", ODS.format("Magnesium")),
 ("potassium", "Potassium", "mg", 4700, "benefit", ["heart", "muscles", "kidneys"], "supports normal heartbeat, muscle contraction and fluid balance", "low intake can raise blood pressure", ODS.format("Potassium")),
 ("zinc", "Zinc", "mg", 11, "benefit", ["skin", "blood"], "supports immune function, wound healing and making new cells", "can slow wound healing and weaken immune function", ODS.format("Zinc")),
 ("vitamin_a", "Vitamin A", "µg", 900, "benefit", ["eyes", "skin", "lungs"], "forms the light-sensing pigment in the retina and supports normal vision and the skin", "can cause poor vision in dim light (night blindness)", ODS.format("VitaminA")),
 ("vitamin_c", "Vitamin C", "mg", 90, "benefit", ["skin", "blood"], "is needed to make collagen, acts as an antioxidant and improves absorption of iron from plants", "a severe shortfall causes scurvy, with tiredness and bleeding gums", ODS.format("VitaminC")),
 ("vitamin_d", "Vitamin D", "µg", 20, "benefit", ["bones", "muscles"], "helps the gut absorb calcium for normal bones", "can cause weak bones: rickets in children and osteomalacia in adults", ODS.format("VitaminD")),
 ("vitamin_e", "Vitamin E", "mg", 15, "benefit", ["skin", "eyes"], "is an antioxidant that helps protect cells", "is rare, and can affect nerves and muscles", ODS.format("VitaminE")),
 ("vitamin_b12", "Vitamin B12", "µg", 2.4, "benefit", ["brain", "blood"], "keeps nerve cells healthy and is needed to form red blood cells", "can cause anaemia, and numbness or tingling in hands and feet", ODS.format("VitaminB12")),
 ("folate", "Folate", "µg", 400, "benefit", ["blood", "brain"], "is needed to make DNA and new cells, including red blood cells", "can cause a type of anaemia; enough folate is especially important before and in early pregnancy", ODS.format("Folate")),
 ("vitamin_b6", "Vitamin B6", "mg", 1.7, "benefit", ["brain", "blood"], "helps make neurotransmitters and haemoglobin", "can cause anaemia and skin changes", ODS.format("VitaminB6")),
 ("vitamin_k", "Vitamin K", "µg", 120, "benefit", ["blood", "bones"], "is needed for normal blood clotting and healthy bones", "can increase bleeding", ODS.format("VitaminK")),
]
NUTRIENTS = {r[0]: dict(id=r[0], name=r[1], unit=r[2], dv=r[3], kind=r[4], body=r[5], function=r[6], shortfall=r[7], source=r[8]) for r in _N}
BENEFICIAL = [k for k, v in NUTRIENTS.items() if v["kind"] == "benefit"]
LIMITS = [k for k, v in NUTRIENTS.items() if v["kind"] == "limit"]

ALIASES = {
 "kcal": ["calorie", "calories", "energy", "kcal"], "protein": ["protein", "proteins", "amino acids"],
 "carbs": ["carbohydrate", "carbohydrates", "carbs", "carb", "starch"], "fat": ["fat", "fats", "lipids"],
 "fiber": ["fiber", "fibre", "roughage"], "sugars": ["sugars"], "sat_fat": ["saturated fat", "saturated fats"],
 "sodium": ["sodium", "salt"], "calcium": ["calcium"], "iron": ["iron", "haemoglobin", "hemoglobin"], "magnesium": ["magnesium"],
 "potassium": ["potassium"], "zinc": ["zinc"], "vitamin_a": ["vitamin a", "vit a", "retinol", "beta carotene"],
 "vitamin_c": ["vitamin c", "vit c", "ascorbic acid"], "vitamin_d": ["vitamin d", "vit d"], "vitamin_e": ["vitamin e", "vit e"],
 "vitamin_b12": ["vitamin b12", "b12", "vit b12", "cobalamin"], "folate": ["folate", "folic acid", "vitamin b9", "b9"],
 "vitamin_b6": ["vitamin b6", "b6", "vit b6"], "vitamin_k": ["vitamin k", "vit k"],
}

BODY = {
 "brain": ("Brain", "The brain runs mainly on glucose, and nerve cells need B vitamins and fats to work and signal normally.", ["carbs", "vitamin_b12", "folate", "vitamin_b6", "iron"]),
 "eyes": ("Eyes", "The retina uses vitamin A to make rhodopsin, the pigment that lets us see in dim light.", ["vitamin_a", "vitamin_e", "zinc"]),
 "heart": ("Heart", "The heart is a muscle that depends on potassium and magnesium for a normal rhythm. Limiting sodium and saturated fat supports healthy blood pressure and cholesterol.", ["potassium", "magnesium", "fiber"]),
 "blood": ("Blood and vessels", "Red blood cells carry oxygen with haemoglobin, which contains iron. Folate and vitamin B12 are needed to form the cells.", ["iron", "folate", "vitamin_b12", "vitamin_k", "vitamin_c"]),
 "bones": ("Bones and teeth", "Bone stores calcium. Vitamin D helps the gut absorb that calcium, and protein forms the framework of bone.", ["calcium", "vitamin_d", "protein", "magnesium", "vitamin_k"]),
 "muscles": ("Muscles", "Muscle is built and maintained from amino acids in protein. Calcium, magnesium and potassium take part in contraction.", ["protein", "magnesium", "potassium", "carbs"]),
 "lungs": ("Lungs", "Vitamin A helps maintain the lining of the airways, and iron-containing haemoglobin carries the oxygen the lungs take in.", ["vitamin_a", "iron", "vitamin_c"]),
 "stomach": ("Stomach and pancreas", "The stomach starts protein digestion. The pancreas releases enzymes that digest protein, fat and starch.", ["protein", "carbs", "fat"]),
 "gut": ("Intestines", "The small intestine absorbs nutrients. Fiber reaches the colon, supports regular bowel movement and feeds gut bacteria.", ["fiber", "carbs", "zinc"]),
 "liver": ("Liver", "The liver stores vitamin A, vitamin B12 and iron, and controls the release of glucose into the blood.", ["vitamin_a", "vitamin_b12", "iron", "protein"]),
 "kidneys": ("Kidneys", "Kidneys balance water, sodium and potassium, and turn vitamin D into its active form.", ["potassium", "vitamin_d", "sodium"]),
 "skin": ("Skin", "Vitamin C is needed to make collagen. Zinc and vitamin A support skin renewal and wound healing.", ["vitamin_c", "zinc", "vitamin_a", "vitamin_e"]),
}

GOALS = {
 "balanced": ("Eat a balanced diet", ["fiber"]),
 "build_muscle": ("Build muscle", ["protein"]),
 "lose_weight": ("Lose weight gradually", ["fiber", "protein"]),
 "gain_weight": ("Gain weight gradually", ["protein", "carbs"]),
 "more_iron": ("Increase iron intake", ["iron", "vitamin_c"]),
 "bone_health": ("Support bone health", ["calcium", "vitamin_d"]),
 "more_fiber": ("Increase fiber intake", ["fiber"]),
}
DIETS = {"none": [], "pescatarian": ["meat"], "vegetarian": ["meat", "fish", "shellfish"],
         "vegan": ["meat", "fish", "shellfish", "egg", "dairy", "animal"]}
ALLERGENS = ["dairy", "egg", "fish", "shellfish", "nuts", "soy", "gluten"]
ACTIVITY = {"sedentary": 1.2, "light": 1.375, "moderate": 1.55, "active": 1.725}


def requirements(p: dict | None) -> dict:
    """Daily targets for one adult. Without body data, falls back to FDA Daily Values and says so."""
    dv = {k: v["dv"] for k, v in NUTRIENTS.items() if v["dv"]}
    if not p or not all(p.get(k) for k in ("sex", "age", "height_cm", "weight_kg")):
        return {"targets": dv, "personal": False, "notes": ["Profile incomplete: general FDA Daily Values (2,000 kcal) are used."], "bmi": None}
    male, age, w, h = p["sex"] == "male", p["age"], p["weight_kg"], p["height_cm"]
    bmr = 10 * w + 6.25 * h - 5 * age + (5 if male else -161)  # Mifflin-St Jeor
    kcal = bmr * ACTIVITY.get(p.get("activity"), 1.55)
    bmi, goal, notes = w / (h / 100) ** 2, p.get("goal", "balanced"), []
    notes.append(f"Energy: Mifflin-St Jeor resting estimate {bmr:.0f} kcal x activity {ACTIVITY.get(p.get('activity'), 1.55)}.")
    if goal == "lose_weight":
        if bmi < 18.5:
            notes.append("Your BMI is below 18.5, so no calorie reduction is applied. Please talk to a health professional about this goal.")
        else:
            kcal = max(kcal * 0.85, bmr, 1500 if male else 1200)
            notes.append("A moderate 15% energy reduction is applied, never below your resting need.")
    elif goal in ("gain_weight", "build_muscle"):
        kcal *= 1.10
        notes.append("A 10% energy increase is applied.")
    g_per_kg = {"build_muscle": 1.6, "lose_weight": 1.2, "gain_weight": 1.2}.get(goal, 0.8)
    protein = min(max(g_per_kg * w, 0.8 * w, kcal * 0.10 / 4), kcal * 0.35 / 4)
    notes.append(f"Protein: {g_per_kg} g per kg body weight, kept within 10-35% of energy.")
    fat = kcal * 0.30 / 9
    t = dict(dv)
    t.update(kcal=kcal, protein=protein, fat=fat, carbs=(kcal - 4 * protein - 9 * fat) / 4, fiber=14 * kcal / 1000, sat_fat=kcal * 0.10 / 9,
             calcium=1200 if (age > 70 or (not male and age > 50)) else 1000 if age > 18 else 1300,
             iron=8 if male and age > 18 else 11 if male else 15 if age <= 18 else 18 if age <= 50 else 8,
             magnesium=(420 if age > 30 else 400 if age > 18 else 410) if male else (320 if age > 30 else 310 if age > 18 else 360),
             potassium=(3400 if age > 18 else 3000) if male else (2600 if age > 18 else 2300), zinc=11 if male else 8 if age > 18 else 9,
             vitamin_a=900 if male else 700, vitamin_c=(90 if age > 18 else 75) if male else (75 if age > 18 else 65), vitamin_d=20 if age > 70 else 15,
             vitamin_e=15, vitamin_b12=2.4, folate=400,
             vitamin_b6=(1.7 if age > 50 else 1.3) if male else (1.5 if age > 50 else 1.3 if age > 18 else 1.2),
             vitamin_k=(120 if age > 18 else 75) if male else (90 if age > 18 else 75))
    return {"targets": {k: round(v, 1) for k, v in t.items()}, "personal": True, "notes": notes, "bmi": round(bmi, 1)}
