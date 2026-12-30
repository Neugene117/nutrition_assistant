# Design and Development of a 3D AI-Based Intelligent Nutrition Assistant Using Expert Systems, Intelligent Search, and Automated Reasoning

Student name(s): [write here]. Registration number: [write here]. University and department: [write here]. Course: Artificial Intelligence. Lecturer: [write here].

## Abstract

This project is a web application that helps adults understand what their food contains, what nutrients do in the body and what to eat next. It joins 14 course topics in one working system: a rule-based expert system, forward and backward chaining, brute-force and heuristic search, classical planning, uncertainty handling, natural language processing, image recognition and a simulated kitchen robot. All food values come from the USDA food composition database. In testing, A\* search found the same optimum as brute force in all 100 trials while examining 85 to 96% fewer states. Forward and backward chaining gave identical conclusions in all 84 cases. The language module understood 71 of 72 test questions, and the robot made no collision in 200 random kitchens.

## 1. Problem statement

Many people do not know which nutrients their meals contain, how much they need, or which available foods would fill a gap. Food tables are accurate but hard to use. General chatbots are easy to use but can invent numbers, and they rarely show how they reached an answer. Calorie counters record food but seldom explain why a food is suggested. An assistant is needed that uses trusted data, reasons openly, admits what it does not know, and presents the result in a form that is easy to explore.

## 2. General objective

To design, build and test a 3D web application that analyses food, explains nutrition and plans meals, using the main techniques of the Artificial Intelligence course.

## 3. Specific objectives

1. Represent foods, nutrients and body functions as symbolic knowledge from a trusted source.
2. Build an expert system that recommends foods and explains each recommendation.
3. Implement forward and backward chaining over one shared rule base.
4. Implement brute-force and heuristic search for food combinations and compare them.
5. Generate daily meal plans and the kitchen actions that carry them out.
6. Understand typed questions and food photos, and handle uncertain input safely.
7. Provide interactive 3D views of the body, foods and a kitchen robot.
8. Test each algorithm and report the results, including its limits.

## 4. System requirements

### 4.1 Functional requirements

| No. | Requirement | Where it is met |
|---|---|---|
| F1 | Register, log in, log out, edit a profile | Login, Profile |
| F2 | Analyse a food by name and amount | Food explorer |
| F3 | Identify a food from a photo, with confirmation | Food explorer |
| F4 | Ask questions and record meals in natural language | AI assistant |
| F5 | Explore the body and foods in 3D | 3D body, Food explorer |
| F6 | Receive explained recommendations | Dashboard |
| F7 | Generate, change and confirm a daily meal plan | Meal planner |
| F8 | See daily and weekly summaries | Dashboard, Meal tracker |
| F9 | Run each algorithm and see its steps | AI lab |
| F10 | Watch a robot collect planned foods | Kitchen robot |

### 4.2 Non-functional requirements

- **Accuracy:** no food value is typed by hand or produced by a text generator.
- **Transparency:** every recommendation shows the rules behind it.
- **Security:** passwords are stored as salted scrypt hashes, login attempts are limited, and each user can reach only their own records.
- **Light weight:** no graphics card, paid service or internet connection is needed after installation. The server used about 350 MB of memory during testing.
- **Usability:** the layout works from 390-pixel phones to desktop screens.

### 4.3 Software and hardware

Python 3.10 or newer, MySQL (or MariaDB 10.4, included in XAMPP), a modern browser with WebGL, and an ordinary laptop with 8 GB of memory. Node.js is needed only to change the frontend.

## 5. System architecture

The React frontend and the Python backend are separate programs that communicate through a REST API. Each backend feature is its own module, so algorithms can be tested without the web server.

![Figure 1. System architecture](images/architecture.png)

| Layer | Technology |
|---|---|
| Frontend | React (JavaScript), Tailwind CSS, Three.js, React Three Fiber |
| Backend | Python, FastAPI, SQLAlchemy |
| Database | MySQL (MariaDB in XAMPP) |
| AI | Own implementations of search, reasoning, planning and robotics; scikit-learn for intent classification; a neural network trained for this project for nutrition questions; MobileNetV2 with ONNX Runtime for photos |

## 6. Database design

Foods and nutrients are stored in third normal form: `food_nutrients` holds one amount per food and nutrient. Planned meals (`plan_meals`) and eaten meals (`meals`) are separate tables. A planned meal creates an eaten meal only when the user confirms it. This separation makes it impossible for an unconfirmed plan to change the user's intake.

![Figure 2. Database design](images/database.png)

## 7. Use case diagram

![Figure 3. Use cases](images/use_case.png)

## 8. Activity diagram

The diagram shows how the assistant records a meal. It asks instead of guessing at three points: unknown food, uncertain name and missing amount.

![Figure 4. Recording a meal through the chat](images/activity.png)

## 9. Sequence diagram

![Figure 5. Making and confirming a meal plan](images/sequence.png)

## 10. AI algorithms and their explanations

### 10.1 Where every course topic is implemented

All paths are inside `backend/app/modules/`.

| Course topic | Implementation | File | Demonstration |
|---|---|---|---|
| A. Symbolic processing | 2,053 facts about 83 foods | `expert_system/knowledge_base.py` | AI lab, Knowledge and rules |
| B. Brute-force search | Checks every food combination | `ai_search/search.py` | AI lab, Search |
| C. Heuristic search | A\* and beam search | `ai_search/search.py` | AI lab, Search |
| D. Control strategies | Priority rules choose the next action | `reasoning/control.py` | AI lab, Uncertainty; chat details |
| E. Forward reasoning | Data-driven rule firing | `reasoning/engine.py` | AI lab, Forward chaining |
| F. Backward reasoning | Goal-driven proof search | `reasoning/engine.py` | AI lab, Backward chaining |
| G. Uncertain knowledge | Certainty factors, Bayes' rule, ranges, questions | `reasoning/engine.py`, `nlp_assistant/`, `image_recognition/` | AI lab, Uncertainty |
| H. Expert system | Five components, 17 rules | `expert_system/`, `recommendations/` | Dashboard, "Why this food?" |
| I. Classical planning | STRIPS operators with A\* | `meal_planning/strips.py` | AI lab, Planning |
| J. Planning and acting | Plan, confirm, replace missing food | `meal_planning/service.py` | Meal planner |
| K. Communicating | Dialogue with memory of open questions | `nlp_assistant/service.py` | AI assistant |
| L. Perceiving | Text, amounts and photos | `image_recognition/vision.py` | Food explorer |
| M. NLP | Trained question model, intent classifier, food name recognition | `nlp_assistant/understanding.py` | AI assistant |
| N. Robotics | Sensing, path planning, replanning | `robotics/simulation.py` | Kitchen robot |

### 10.2 Symbolic knowledge

Knowledge is written as predicates, for example `is_a(egg, protein)`, `high_in(egg, protein)` and `supports(protein, muscles)`. The program derives these facts from USDA numbers. A food is `high_in` a nutrient when one serving gives at least 20% of the FDA Daily Value, and a `source_of` it at 10 to 19%. These limits follow the US food label rules.

### 10.3 Expert system

| Component | In this project |
|---|---|
| Knowledge base | Facts derived from USDA data and nutrient functions from NIH fact sheets |
| Rule base | 17 IF/THEN rules, each with a certainty factor |
| Inference engine | Forward and backward chaining |
| User interface | Dashboard, chat and AI lab |
| Explanation module | Rebuilds the chain of rules behind a conclusion |

Rule R6 is the example from the project brief: IF `needs(user, n)` AND `high_in(f, n)` THEN `candidate(f, n)`, certainty 0.95. Rule R11 then accepts a candidate only if it is not excluded by diet, allergy or taste, is not an occasional food, and does not add to a limit already passed.

### 10.4 Forward and backward chaining

Forward chaining starts from known facts. In each cycle it matches all rules, collects the instances that have not fired, and fires them until nothing new appears. Rules that use negation run in later stages, so "not excluded" is tested only after all exclusions are known.

Backward chaining starts from a goal such as `recommend(user, ?food, iron)`. It looks for matching facts, then for rules whose conclusion matches, and proves their conditions as sub-goals. The result is a proof tree.

![Figure 6. Backward chaining in the AI lab](images/lab_backward.jpg)

### 10.5 Brute-force and heuristic search

The task is to choose *k* foods whose totals are closest to energy, protein, carbohydrate and fat targets. The cost also counts missing fiber, excess sodium and missing food groups. Brute force checks all C(*n*, *k*) combinations.

A\* builds a meal one food at a time. For each partial meal it calculates the lowest and highest totals the remaining picks could still add. The heuristic is the cost if the best value in that range were reached. It never overestimates, so the first complete meal taken from the queue is optimal. Beam search keeps only the 40 best partial meals at each level. It is faster on the full food list but not guaranteed optimal, so the meal planner uses it.

![Figure 7. Both searches on the same input](images/lab_search.jpg)

### 10.6 Uncertainty

Each recorded food has a name certainty and an amount certainty, which are multiplied. A corrected spelling lowers the first, and a household measure or an assumed serving lowers the second. If the user does not know the amount, one typical serving is assumed and the energy is shown as a range from half to one and a half times the estimate. This range is a design choice, not a statistical interval. Evidence from two rules for the same conclusion is combined with the MYCIN formula CF = a + b(1 − a). For photos, a text hint updates the image probability with Bayes' rule.

![Figure 8. Uncertain input](images/lab_uncertainty.jpg)

### 10.7 Control strategy

The current situation is compared with 14 condition-action pairs. All matching actions form a conflict set, and the one with the highest priority is chosen. Safety support has the highest priority, followed by referral to a professional, clarifying food, asking for an amount and finally answering.

### 10.8 Planning and acting

Daily energy uses the Mifflin-St Jeor equation, and vitamin and mineral targets use the Dietary Reference Intakes. Beam search selects foods for each meal, and hill climbing adjusts portions. Each meal receives its share of what the day still lacks, so later meals correct earlier ones.

A STRIPS planner then orders the kitchen actions. For example, `cook(egg)` needs `clean(egg)` and `stove_on`, and adds `ready(egg)`. A\* searches forward with the h_max heuristic. A separate checker executes every plan step by step. If a food is missing in the real kitchen, only that meal is planned again.

### 10.9 Natural language processing

Names of foods, nutrients and body parts are found by longest match, then by fuzzy matching for spelling errors. They are replaced by placeholders, so "nutrients in banana" and "nutrients in rice" have the same shape. TF-IDF features of words and characters feed a logistic regression classifier with 17 intents, trained on 229 example sentences. Answers are composed from the knowledge base, so numbers cannot be invented. Questions about nutrition go to a second model trained for this project. A small language model (MiniLM) turns the sentence into 384 numbers, once as typed and once with names replaced, and a neural network with one hidden layer of 128 units chooses one of 49 kinds of question. It was trained on 2,912 example questions. The answer then comes from a knowledge base with 29 topics for each of five foods (carrot, banana, salmon, milk and kidney beans) and with the role, benefits, excess and deficiency of 21 nutrients. If the model is unsure or the topic is unknown, the assistant says so.

### 10.10 Image perception

MobileNetV2, trained on ImageNet, classifies the whole photo and five overlapping crops. Twenty-four of its classes are mapped to 21 foods. The user must always confirm the result.

### 10.11 Robot

The kitchen is a 14 by 10 grid. The robot knows the furniture but not the extra boxes. Its sensor sees two cells and cannot see through objects. It plans with A\* and Manhattan distance, moves one cell, senses again, and replans when a new box blocks its path.

## 11. Implementation

The backend has 13 feature modules and one AI demonstration module, with a separate file for each algorithm. Normal users see one screen after login: their saved conversations, the chat and the 3D body. The body starts as a plain glass figure. An answer brings the parts it is about into view, all together: for bones and muscles, one side shows the muscles and the other the skeleton. The assistant then asks whether to explain the view. If the user agrees, it speaks and shows each effect with an animation, such as the heartbeat, breathing, muscle contraction and nutrients travelling in the blood. The full version at the address `/lecturer` has nine pages and is used for the demonstration. The body uses real anatomical scans reduced to about 10 MB, with a lighter set for computers without a graphics card. Each of the 83 foods has a 3D model: free ready-made models where available, and models built from simple shapes for foods such as avocado, cassava and beans.

![Figure 9. Muscles and skeleton shown together](images/body.jpg)

![Figure 10. The heart during the voice explanation](images/heart.jpg)

![Figure 11. Food explorer](images/food.jpg)

![Figure 12. Dashboard](images/dashboard.jpg)

![Figure 13. AI assistant](images/assistant.jpg)

![Figure 14. Meal planner](images/planner.jpg)

![Figure 15. Kitchen robot after a delivery](images/robot.jpg)

## 12. Testing and evaluation

### 12.1 Method

There are 298 automated tests, run against a real MySQL-compatible database (MariaDB 10.4), and two browser tests with 51 checks that use the application like a user. The script `backend/evaluate.py` reproduces every number in this chapter. Times were measured on a two-core server without a graphics card and will differ on other computers.

### 12.2 Accuracy of nutrition data

All 83 foods are copied by program from USDA SR28. Tests confirm that the database equals the source for every value, that 12 spot values are correct, and that energy agrees with the protein, carbohydrate and fat values.

### 12.3 Search

Each row is the average of 20 random problems.

| Foods | Per meal | Combinations | A\* states | Fewer states | Brute force | A\* | Same optimum |
|---|---|---|---|---|---|---|---|
| 10 | 3 | 120 | 18 | 85.3% | 0.5 ms | 0.3 ms | 20/20 |
| 14 | 4 | 1,001 | 87 | 91.3% | 3.7 ms | 1.4 ms | 20/20 |
| 18 | 4 | 3,060 | 168 | 94.5% | 10.5 ms | 3.3 ms | 20/20 |
| 20 | 5 | 15,504 | 731 | 95.3% | 60.2 ms | 18.8 ms | 20/20 |
| 22 | 5 | 26,334 | 1,197 | 95.5% | 103.5 ms | 33.2 ms | 20/20 |

### 12.4 Other modules

| Module | Test | Result |
|---|---|---|
| Reasoning | 84 combinations of goal, diet and allergy | Forward and backward results identical in 84/84 |
| Expert system | Four restricted diets and allergies | No excluded food was ever recommended |
| Planning | 112 plans for 7 goals, 4 people and 4 diets | Average score 92.9/100, lowest 85; energy 87 to 103% of target; all meals complete |
| Classical planning | 448 action plans | 448 valid when executed step by step |
| NLP intent | 72 new questions | 71 correct (98.6%) |
| Question model | 89 new questions, 49 kinds | 80 correct (89.9%) |
| NLP food and amount | 14 sentences | 14 correct |
| Vision | 18 photos (16 foods, 2 without food) | 18 correct |
| Robot | 200 random kitchens, 600 foods | 577 delivered, 23 correctly reported as unreachable, 0 collisions, 144 replans |
| Robot path | A\* compared with breadth-first search | Always the shortest path, with 26% of the cells explored |

### 12.5 Errors found and corrected

Testing changed the program. These errors were found and fixed:

1. After "I ate beans", the question "what does lack of vitamin a cause" recorded a meal, because "a" was read as an amount.
2. "Chiken, 200 g of rice" gave the 200 g to the chicken.
3. Backward chaining counted shared evidence twice, so its certainty was too high. Evidence is now combined at the sub-goal it supports.
4. The planner could leave out the protein food at dinner and state wrongly that none was available.
5. Beef liver was recommended although one serving passes the safe upper limit for vitamin A. Rule R17 now prevents this.

## 13. Results and discussion

**Search.** The heuristic keeps the optimum and reduces the states examined by more than 90% on larger lists. The time saved is smaller, about three times, because each A\* step does more work than one brute-force check.

**Reasoning.** Two different strategies reaching the same results is strong evidence that the engine applies the rules correctly. It does not prove that the rules themselves are complete.

**Planning.** Vegan plans scored lower on average (89.4) than unrestricted plans (94.5). Vitamin D was below 70% of target in 90 of 112 plans and vitamin B12 in 29. This reflects the foods: few contain vitamin D, and B12 occurs naturally only in animal foods. The application tells the user this.

**Limitations**

- The NLP test questions were written by the developers. Real users will phrase questions in ways the classifier has not met, so accuracy in use will probably be lower.
- The question model chose the right kind of question in 89.9% of 89 new questions, so about one question in ten may be answered on a neighbouring topic.
- Only five foods have in-depth knowledge. The other foods have USDA values and general effects.
- The arteries and veins of the arms, legs and head are drawn along the bones, because the scans contain only those of the trunk.
- The photos come from ImageNet, the collection the vision model was trained on, so 18/18 is optimistic. The model knows 21 foods and does not know dishes such as ugali.
- The 83 foods are from a US database. Local varieties and recipes can differ.
- Requirements are for healthy adults. Pregnancy, breastfeeding and illness are not covered.
- The rules have not been reviewed by a dietitian.
- The robot moves on a grid with a perfect sensor and always knows its position.
- No study with real users has been done, so usability was checked only by the browser test and by inspection.

## 14. Conclusion and recommendations

The project met its objectives. It shows that classical AI methods can work together in one useful application, and that a system built on rules and trusted data can explain its answers and say when it is unsure. The strongest results are the matching optimum in search, the agreement of the two reasoning strategies and the valid action plans.

Recommended next steps are to add local foods and recipes from regional food tables, test the assistant with real users, have a dietitian review the rules, train the vision model on local dishes, and add uncertain movement and sensing to the robot.

## References

1. US Department of Agriculture, Agricultural Research Service. *USDA National Nutrient Database for Standard Reference, Release 28*. 2015.
2. US Food and Drug Administration. *Daily Value on the Nutrition and Supplement Facts Labels*. <https://www.fda.gov/food/nutrition-facts-label/daily-value-nutrition-and-supplement-facts-labels>
3. National Institutes of Health, Office of Dietary Supplements. *Health professional fact sheets*. <https://ods.od.nih.gov/>
4. Mifflin MD, St Jeor ST, et al. A new predictive equation for resting energy expenditure in healthy individuals. *American Journal of Clinical Nutrition*, 1990.
5. Hart PE, Nilsson NJ, Raphael B. A formal basis for the heuristic determination of minimum cost paths. *IEEE Transactions on Systems Science and Cybernetics*, 1968.
6. Fikes RE, Nilsson NJ. STRIPS: A new approach to the application of theorem proving to problem solving. *Artificial Intelligence*, 1971.
7. Shortliffe EH, Buchanan BG. A model of inexact reasoning in medicine. *Mathematical Biosciences*, 1975.
8. Sandler M, et al. MobileNetV2: Inverted residuals and linear bottlenecks. *CVPR*, 2018.
9. Mitsuhashi N, et al. BodyParts3D: 3D structure database for anatomical concepts. *Nucleic Acids Research*, 2009.
10. Browne K, et al. Human Reference Atlas, 3D Reference Object Library. HuBMAP. <https://humanatlas.io/3d-reference-library>
11. Reimers N, Gurevych I. Sentence-BERT: Sentence embeddings using Siamese BERT-networks. *EMNLP*, 2019.
12. Russell S, Norvig P. *Artificial Intelligence: A Modern Approach*. 4th edition, 2020.
