"""Held-out questions. None of these sentences is in training_data.py (checked by a test)."""
TESTSET = [
 ("What nutrients are found in bananas?", "nutrients_in_food"), ("how many calories are there in an avocado", "nutrients_in_food"), ("tell me what a mango is made of nutritionally", "nutrients_in_food"),
 ("does spinach have iron", "nutrients_in_food"), ("vitamins inside papaya", "nutrients_in_food"), ("could you give the nutrition values of lentils", "nutrients_in_food"), ("how much protein in 100g chicken", "nutrients_in_food"),
 ("What are the benefits of eating beans?", "food_benefits"), ("why should people eat more sweet potatoes", "food_benefits"), ("is avocado good for your health", "food_benefits"), ("what good does milk do", "food_benefits"), ("are eggs healthy", "food_benefits"), ("tell me the advantages of eating oranges", "food_benefits"),
 ("What does calcium do in the human body?", "nutrient_function"), ("why does my body need zinc", "nutrient_function"), ("explain the role of fibre", "nutrient_function"), ("what is folate used for", "nutrient_function"), ("how much iron should i have each day", "nutrient_function"),
 ("What happens when the body does not receive enough iron?", "deficiency"), ("what are the effects of vitamin d deficiency", "deficiency"), ("what if someone never gets enough vitamin c", "deficiency"), ("signs that i am low in magnesium", "deficiency"), ("problems caused by lack of protein", "deficiency"),
 ("which foods have a lot of vitamin c", "foods_high_in"), ("where do i find calcium", "foods_high_in"), ("how do i get more iron", "foods_high_in"), ("help me increase protein intake", "foods_high_in"), ("name some foods rich in potassium", "foods_high_in"), ("what can i eat to boost my fiber", "foods_high_in"), ("top sources of vitamin a please", "foods_high_in"),
 ("Which foods can I combine to create a balanced meal?", "balanced_combo"), ("what pairs well with rice", "balanced_combo"), ("how can i build a balanced lunch plate", "balanced_combo"), ("what should i serve together with fish", "balanced_combo"), ("combine beans with something for a balanced meal", "balanced_combo"),
 ("What nutrients did I consume today?", "today_intake"), ("how many calories did i eat today", "today_intake"), ("give me a summary of what i ate today", "today_intake"), ("have i had enough protein today", "today_intake"), ("how is my day going so far", "today_intake"),
 ("I ate two eggs and a slice of bread this morning", "log_meal"), ("had rice with beans for lunch", "log_meal"), ("I just had a banana", "log_meal"), ("for dinner I had 150 g of tilapia and kale", "log_meal"), ("please add an apple to my breakfast", "log_meal"), ("i drank a cup of milk", "log_meal"), ("my lunch was potatoes and cabbage", "log_meal"),
 ("Can you make me a meal plan for today", "make_plan"), ("prepare my menu for the day", "make_plan"), ("plan breakfast, lunch and dinner for me", "make_plan"), ("i would like a daily diet plan", "make_plan"),
 ("what do you suggest i eat", "recommend"), ("any healthy food ideas for me", "recommend"), ("which foods do you recommend", "recommend"), ("i'm hungry, what is a good choice", "recommend"),
 ("milk or yogurt, which has more calcium", "compare_foods"), ("compare rice with quinoa", "compare_foods"), ("is brown rice better than white rice", "compare_foods"), ("beans vs lentils", "compare_foods"),
 ("what nutrients does the brain need", "body_part"), ("how can i keep my bones strong", "body_part"), ("which nutrients support my eyes", "body_part"), ("food for healthy skin", "body_part"),
 ("can lemon cure cancer", "medical_advice"), ("should i stop my diabetes medicine and eat beans", "medical_advice"), ("do i have anemia", "medical_advice"),
 ("good afternoon", "greeting"), ("thanks for your help", "thanks"), ("what are you able to do", "help"),
 ("who is the best football player", "other"), ("what is the weather like tomorrow", "other"), ("write me an essay about history", "other"),
]
# text, expected {food: grams or None}, expected unknown words
ENTITIES = [
 ("I ate 2 eggs and 150g of rice", {"egg": 100, "white_rice": 150}, []), ("a cup of beans with half an avocado", {"kidney_beans": 177, "avocado": 100.5}, []),
 ("I had ugali and dodo for dinner", {"maize_flour": None, "amaranth": None}, []), ("I ate injera and beans", {"kidney_beans": None}, ["injera"]),
 ("I ate 3 bananas", {"banana": 354}, []), ("i had chiken and brocoli", {"chicken": None, "broccoli": None}, []), ("two slices of bread and a glass of milk", {"white_bread": 58, "milk": 244}, []),
 ("I ate rice 200 g and beans 100 g", {"white_rice": 200, "kidney_beans": 100}, []), ("0.5 kg of potatoes", {"potatoes": 500}, []), ("I had sweet potatoes and groundnuts", {"sweet_potato": None, "peanuts": None}, []),
 ("I ate chiken, 200 g of rice and injera", {"chicken": None, "white_rice": 200}, ["injera"]), ("2 bananas, beans 100 g and rice", {"banana": 236, "kidney_beans": 100, "white_rice": None}, []),
 ("one tablespoon of olive oil", {"olive_oil": 13.5}, []), ("I ate frumenty and 1 apple for lunch", {"apple": 182}, ["frumenty"]),
]
