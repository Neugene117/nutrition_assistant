"""What each nutrient does in each body part, and what too much or too little of it does.

Summarised from the NIH Office of Dietary Supplements fact sheets, the National Academies Dietary Reference Intakes and
the FDA Daily Values. The reference link of each nutrient is in expert_system/nutrients.py.

parts : body part -> (short title, one plain sentence). The first parts are the most important ones.
much / little : (sentence, body parts shown in 3D)
"""
NUTRIENT_KB = {
 "kcal": dict(
  role="Energy is measured in kilocalories. It comes from carbohydrate and protein (4 kcal per gram each) and fat (9 kcal per gram). Every cell turns these fuels into ATP, the molecule that powers it.",
  parts={
   "muscles": ("Movement and heat", "Muscle cells burn glucose and fatty acids to contract, which moves the body and keeps it warm."),
   "brain": ("Constant fuel", "The brain uses about a fifth of the energy the body spends at rest, nearly all of it as glucose."),
   "heart": ("Every heartbeat", "The heart never rests. It gets most of its energy from fatty acids and the rest mainly from glucose and lactate."),
   "liver": ("Energy store", "The liver stores glucose as glycogen and releases it between meals to keep blood sugar steady."),
   "gut": ("Absorption", "The small intestine absorbs glucose, amino acids and fats and passes them to the blood and lymph.")},
  much=("Regularly taking in more energy than you use is stored as body fat. Over time this raises the risk of type 2 diabetes, heart disease, high blood pressure and fatty liver.", ["liver", "heart", "blood"]),
  little=("Too little energy makes the body use its fat and then its muscle. This causes weight loss, tiredness, feeling cold, poor concentration and weaker immunity.", ["muscles", "brain"])),
 "protein": dict(
  role="Protein is digested into amino acids, which the body uses to build and repair tissue and to make enzymes, hormones and antibodies.",
  parts={
   "muscles": ("Build and repair", "Amino acids rebuild muscle fibres after use and help them grow when you exercise."),
   "bones": ("Bone framework", "About half of bone volume is protein, mostly collagen, which holds the minerals and gives bone some flexibility."),
   "blood": ("Carrier proteins", "Amino acids form haemoglobin, which carries oxygen, and albumin, which keeps fluid inside the blood vessels."),
   "skin": ("Skin, hair and nails", "Amino acids form collagen and keratin, the main proteins of skin, hair and nails."),
   "stomach": ("Digestion starts here", "Stomach acid and the enzyme pepsin begin to break protein into smaller pieces."),
   "liver": ("Processing centre", "The liver uses amino acids to make blood proteins and turns their waste nitrogen into urea.")},
  much=("Healthy kidneys normally cope with a higher protein intake. In people who already have kidney disease, a lot of protein can make the damage progress faster. Very high intakes can also crowd out fiber-rich foods.", ["kidneys"]),
  little=("Too little protein causes loss of muscle, slow wound healing and weaker immunity. A severe lack causes swelling, because blood proteins fall and fluid leaks into the tissues.", ["muscles", "skin", "blood"])),
 "carbs": dict(
  role="Carbohydrates are digested into glucose, the body's quickest main fuel. They give 4 kcal per gram.",
  parts={
   "brain": ("Main fuel", "The brain normally runs on glucose and needs a steady supply of it to think and concentrate."),
   "muscles": ("Fuel for exercise", "Muscles store glucose as glycogen and use it most during hard or fast exercise."),
   "liver": ("Blood sugar control", "The liver stores glucose as glycogen and releases it when blood sugar begins to fall."),
   "gut": ("Digestion", "Enzymes in the small intestine split starch and sugar into glucose, which is then absorbed.")},
  much=("Large amounts of refined carbohydrate and sugar raise blood sugar quickly, feed the bacteria that cause tooth decay, and are stored as fat when they exceed your needs.", ["pancreas", "liver", "teeth"]),
  little=("Very low carbohydrate intake makes the liver produce ketones as a replacement fuel. It can cause tiredness, headache and constipation, especially at first.", ["brain", "muscles", "gut"])),
 "fat": dict(
  role="Fat is the most concentrated fuel, with 9 kcal per gram. It also builds cell membranes and is needed to absorb vitamins A, D, E and K.",
  parts={
   "heart": ("Long-lasting fuel", "Fatty acids are the main fuel of the resting heart. Unsaturated fats also support healthy blood cholesterol."),
   "brain": ("Cell structure", "Much of the dry weight of the brain is fat. It forms the membranes and the insulation of nerve cells."),
   "skin": ("Barrier and insulation", "Fat in and under the skin keeps in warmth and water."),
   "gut": ("Vitamin absorption", "Fat in a meal lets the small intestine absorb vitamins A, D, E and K."),
   "muscles": ("Endurance fuel", "Muscles burn fatty acids at rest and during long, gentle exercise.")},
  much=("Too much fat supplies excess energy that is stored as body fat. Too much saturated and trans fat raises LDL cholesterol, which narrows the arteries over time.", ["blood", "heart", "liver"]),
  little=("Very low fat intake reduces the absorption of vitamins A, D, E and K and can cause dry skin and a lack of essential fatty acids.", ["skin", "gut"])),
 "fiber": dict(
  role="Fiber is plant carbohydrate that the small intestine cannot digest, so it reaches the large intestine almost unchanged.",
  parts={
   "gut": ("Regular movement", "Fiber adds bulk and holds water, which keeps bowel movements soft and regular. Helpful bacteria feed on it."),
   "heart": ("Lower cholesterol", "Soluble fiber binds bile acids in the gut, so the liver uses up cholesterol to replace them."),
   "blood": ("Steadier blood sugar", "Soluble fiber slows the absorption of glucose, so blood sugar rises more gently."),
   "stomach": ("Feeling full", "Fiber-rich food takes up space and leaves the stomach more slowly, so you feel full for longer.")},
  much=("A sudden large increase in fiber can cause gas, bloating and cramps. A very large amount with too little water can cause constipation, and it can slightly reduce the absorption of iron, zinc and calcium.", ["gut"]),
  little=("Too little fiber leads to constipation. A long-term low intake is linked with a higher risk of heart disease, type 2 diabetes and bowel cancer.", ["gut", "heart"])),
 "sugars": dict(
  role="Sugars are simple carbohydrates that give quick energy. Sugar inside whole fruit and milk comes with other nutrients, while added sugar brings only energy.",
  parts={
   "brain": ("Quick fuel", "Sugar becomes blood glucose within minutes, and the brain can use it as fuel."),
   "muscles": ("Fast energy", "Working muscles take up glucose quickly during exercise.")},
  much=("Too much added sugar causes tooth decay, supplies excess energy that is stored as fat, including in the liver, and is linked with type 2 diabetes and heart disease.", ["teeth", "liver", "pancreas", "heart"]),
  little=("You do not need to eat sugar. The body makes all the glucose it needs from starch, and it can make some from protein.", [])),
 "sat_fat": dict(
  role="Saturated fat is an energy source with 9 kcal per gram. The body can make all it needs, so guidelines advise a limit.",
  parts={"liver": ("Cholesterol control", "A high intake makes the liver clear less LDL cholesterol from the blood.")},
  much=("Too much saturated fat raises LDL cholesterol. LDL collects in artery walls and raises the risk of heart attack and stroke.", ["blood", "heart", "brain"]),
  little=("There is no known harm from eating little saturated fat, because the body makes its own.", [])),
 "sodium": dict(
  role="Sodium, found mainly in salt, controls fluid balance and lets nerves and muscles pass electrical signals.",
  parts={
   "blood": ("Fluid balance", "Sodium holds water in the blood and helps set its volume and pressure."),
   "brain": ("Nerve signals", "Nerve cells send signals by letting sodium flow in through their membranes."),
   "muscles": ("Contraction signal", "Sodium carries the electrical signal that starts a muscle contraction."),
   "kidneys": ("Balance control", "The kidneys keep or remove sodium to hold the level in the blood steady.")},
  much=("Too much sodium draws water into the blood and raises blood pressure. This strains the heart and kidneys and raises the risk of stroke.", ["blood", "heart", "kidneys", "brain"]),
  little=("A shortage from food is rare. Heavy sweating, vomiting or drinking extreme amounts of water can lower blood sodium and cause headache, confusion and muscle cramps.", ["brain", "muscles"])),
 "calcium": dict(
  role="Calcium is the main mineral of bones and teeth. A small amount in the blood controls muscles, nerves and clotting.",
  parts={
   "bones": ("Hardness and strength", "About 98% of the body's calcium is in the skeleton, where it forms the crystals that make bone hard."),
   "teeth": ("Hard enamel", "Calcium and phosphate form the enamel and dentine of the teeth."),
   "muscles": ("Contraction switch", "Calcium released inside a muscle fibre lets its filaments slide, so the muscle contracts."),
   "heart": ("Heartbeat", "Calcium enters heart cells with every beat and makes them contract."),
   "blood": ("Clotting", "Several clotting factors need calcium to stop bleeding.")},
  much=("Too much calcium, usually from supplements, can cause constipation and kidney stones. The adult upper limit is 2,500 mg a day up to age 50 and 2,000 mg after that.", ["kidneys", "gut"]),
  little=("With too little calcium, the body takes it out of the bones. They lose strength over the years, which leads to osteoporosis and fractures.", ["bones", "teeth"])),
 "iron": dict(
  role="Iron is the oxygen-binding centre of haemoglobin in blood and of myoglobin in muscle.",
  parts={
   "blood": ("Oxygen transport", "Iron in red blood cells picks up oxygen in the lungs and carries it to every tissue."),
   "muscles": ("Oxygen store", "Myoglobin in muscle uses iron to hold oxygen ready for work."),
   "brain": ("Alertness", "The brain needs iron for its oxygen supply and to make some of its chemical messengers."),
   "lungs": ("Oxygen pick-up", "Blood passing through the lungs loads oxygen onto the iron in haemoglobin."),
   "liver": ("Iron store", "The liver stores spare iron as ferritin.")},
  much=("Too much iron from supplements causes stomach pain, constipation and nausea. A large overdose can be fatal, especially for children. In people with haemochromatosis, iron builds up and damages the liver and heart.", ["stomach", "liver", "heart"]),
  little=("Too little iron causes iron-deficiency anaemia: fewer healthy red blood cells, tiredness, pale skin, shortness of breath and poor concentration.", ["blood", "brain", "muscles", "skin"])),
 "magnesium": dict(
  role="Magnesium helps more than 300 enzymes, including those that make protein and release energy.",
  parts={
   "muscles": ("Relaxation", "Magnesium balances calcium so that a muscle can relax after it contracts."),
   "heart": ("Steady rhythm", "Magnesium helps move potassium and calcium across heart cells, which keeps the rhythm normal."),
   "bones": ("Bone structure", "More than half of the body's magnesium is stored in bone."),
   "brain": ("Calm signalling", "Magnesium helps control how strongly nerve cells respond to signals.")},
  much=("Magnesium from food is safe because the kidneys remove the excess. High doses from supplements or laxatives cause diarrhoea, and very large doses can slow the heart.", ["gut", "heart"]),
  little=("Early signs are loss of appetite, tiredness and weakness. A severe lack causes cramps, numbness and an abnormal heart rhythm.", ["muscles", "heart"])),
 "potassium": dict(
  role="Potassium is the main mineral inside cells. Together with sodium it creates the electrical charge used by nerves and muscles.",
  parts={
   "heart": ("Regular heartbeat", "Potassium resets heart cells after each beat, which keeps the rhythm regular."),
   "muscles": ("Contraction", "Muscle fibres need potassium to recover their electrical charge between contractions."),
   "blood": ("Lower blood pressure", "Potassium relaxes the vessel walls and helps the body remove sodium."),
   "kidneys": ("Fluid balance", "The kidneys use potassium to balance sodium and water.")},
  much=("Healthy kidneys remove extra potassium from food. With advanced kidney disease or some blood pressure medicines it can build up in the blood and cause a dangerous heart rhythm.", ["heart", "kidneys"]),
  little=("Low potassium intake can raise blood pressure and the risk of kidney stones. A severe lack causes muscle weakness and an irregular heartbeat.", ["heart", "muscles", "blood"])),
 "zinc": dict(
  role="Zinc is needed by the immune system and by many enzymes, and for making DNA and protein.",
  parts={
   "skin": ("Wound healing", "Zinc helps new skin cells grow and close a wound."),
   "blood": ("Immune cells", "White blood cells need zinc to develop and to fight infection."),
   "eyes": ("Retina", "The retina holds a lot of zinc, which helps vitamin A do its work there.")},
  much=("Too much zinc, usually from supplements, causes nausea and vomiting. Long-term high doses block copper absorption and weaken immunity. The adult upper limit is 40 mg a day.", ["stomach", "blood"]),
  little=("Too little zinc slows wound healing, weakens immunity, dulls taste and slows growth in children.", ["skin", "blood"])),
 "vitamin_a": dict(
  role="Vitamin A is needed for vision, for healthy skin and airway linings, and for immunity. Orange vegetables supply it as beta-carotene, which the body converts.",
  parts={
   "eyes": ("Seeing in dim light", "The retina turns vitamin A into rhodopsin, the pigment that detects dim light."),
   "skin": ("Skin renewal", "Vitamin A guides new skin cells as they grow and mature."),
   "lungs": ("Airway lining", "Vitamin A keeps the moist lining of the airways healthy, which helps keep germs out."),
   "liver": ("Storage", "The liver stores most of the body's vitamin A and releases it when needed.")},
  much=("Too much ready-made vitamin A, from supplements or a lot of liver, can damage the liver, weaken bones and cause birth defects. The adult upper limit is 3,000 µg a day. Beta-carotene from vegetables does not cause this.", ["liver", "bones"]),
  little=("Too little vitamin A causes night blindness and dry eyes. A severe lack can cause permanent blindness, and it makes infections more serious.", ["eyes", "lungs"])),
 "vitamin_c": dict(
  role="Vitamin C is needed to make collagen. It is also an antioxidant and helps the gut absorb iron from plants.",
  parts={
   "skin": ("Collagen", "Vitamin C lets skin cells build strong collagen, which also heals wounds."),
   "blood": ("Vessels and iron", "Vitamin C keeps vessel walls strong and increases the iron absorbed from plants."),
   "teeth": ("Healthy gums", "Gums need collagen, so they depend on vitamin C."),
   "bones": ("Bone collagen", "The protein framework of bone needs vitamin C.")},
  much=("Doses above 2,000 mg a day, usually from supplements, can cause diarrhoea and stomach cramps, and can raise the risk of kidney stones in some people.", ["gut", "kidneys"]),
  little=("A severe lack causes scurvy: tiredness, bleeding gums, easy bruising, joint pain and slow healing.", ["teeth", "skin", "blood"])),
 "vitamin_d": dict(
  role="Vitamin D helps the gut absorb calcium. The skin makes it in sunlight, and a few foods contain it.",
  parts={
   "gut": ("Calcium absorption", "Active vitamin D switches on calcium absorption in the small intestine."),
   "bones": ("Strong bones", "By keeping calcium available, vitamin D lets bone harden properly."),
   "muscles": ("Muscle strength", "Muscles need vitamin D to work normally."),
   "kidneys": ("Activation", "The kidneys turn vitamin D into its active form."),
   "skin": ("Made in sunlight", "Skin makes vitamin D when sunlight reaches it.")},
  much=("Too much vitamin D, almost always from supplements, raises blood calcium. This causes nausea, weakness and kidney stones, and can damage the kidneys. The adult upper limit is 100 µg a day.", ["kidneys", "stomach"]),
  little=("Too little vitamin D causes rickets in children and soft, painful bones and weak muscles in adults.", ["bones", "muscles"])),
 "vitamin_e": dict(
  role="Vitamin E is an antioxidant that protects the fats in cell membranes.",
  parts={
   "skin": ("Cell protection", "Vitamin E helps protect skin cells from oxidative damage."),
   "eyes": ("Retina protection", "The retina is rich in fats that vitamin E helps to protect."),
   "blood": ("Immune cells", "Vitamin E supports the work of immune cells.")},
  much=("Vitamin E from food is safe. High-dose supplements can increase bleeding, especially with blood-thinning medicine. The adult upper limit is 1,000 mg a day.", ["blood"]),
  little=("A shortage is rare. It can damage nerves and muscles and weaken vision and immunity.", ["muscles", "eyes", "brain"])),
 "vitamin_b12": dict(
  role="Vitamin B12 keeps nerves healthy and is needed to make DNA and red blood cells. It occurs naturally only in animal foods.",
  parts={
   "brain": ("Nerve protection", "Vitamin B12 maintains myelin, the insulation around nerve fibres."),
   "blood": ("Red blood cells", "The bone marrow needs vitamin B12 to make normal red blood cells."),
   "stomach": ("Release and binding", "The stomach releases B12 from food and makes intrinsic factor, which it needs to be absorbed."),
   "liver": ("Long-term store", "The liver stores enough vitamin B12 for years.")},
  much=("No upper limit has been set, because high intakes have not been shown to cause harm.", []),
  little=("Too little vitamin B12 causes anaemia, tiredness, and numbness or tingling in the hands and feet. Nerve damage can become permanent. Vegans need a fortified food or a supplement.", ["blood", "brain"])),
 "folate": dict(
  role="Folate (vitamin B9) is needed to make DNA and to divide cells.",
  parts={
   "blood": ("New red blood cells", "The bone marrow uses folate to make red blood cells."),
   "brain": ("Early development", "Enough folate before and in early pregnancy protects the baby's brain and spinal cord.")},
  much=("Folate from food is safe. Too much folic acid from supplements, above 1,000 µg a day, can hide a vitamin B12 deficiency while nerve damage continues.", ["brain"]),
  little=("Too little folate causes anaemia with large red blood cells, tiredness and mouth sores. In early pregnancy it raises the risk of neural tube defects.", ["blood", "brain"])),
 "vitamin_b6": dict(
  role="Vitamin B6 helps more than 100 enzymes, mostly those that handle protein.",
  parts={
   "brain": ("Chemical messengers", "The brain needs vitamin B6 to make serotonin, dopamine and GABA."),
   "blood": ("Haemoglobin", "Vitamin B6 is needed to make haemoglobin."),
   "liver": ("Protein handling", "The liver uses vitamin B6 to process amino acids and release glucose.")},
  much=("Food does not supply too much. High-dose supplements taken for a long time can damage nerves and cause numbness.", ["brain"]),
  little=("Too little vitamin B6 can cause anaemia, a skin rash, cracked lips, low mood and weaker immunity.", ["blood", "skin", "brain"])),
 "vitamin_k": dict(
  role="Vitamin K activates the proteins that make blood clot, and proteins that help build bone.",
  parts={
   "blood": ("Clotting", "Vitamin K switches on clotting factors, so a wound stops bleeding."),
   "bones": ("Bone protein", "Vitamin K activates osteocalcin, a protein that helps bind calcium in bone."),
   "liver": ("Where factors are made", "The liver uses vitamin K to make the clotting factors.")},
  much=("Vitamin K from food has no known harm and no upper limit. Sudden changes in intake can disturb the medicine warfarin.", ["blood"]),
  little=("Too little vitamin K causes bruising and bleeding. Newborn babies are most at risk, so they are usually given a dose at birth.", ["blood"])),
}

# Extra facts about body parts that are not in expert_system.nutrients.BODY
PART_NAME = dict(brain="brain", eyes="eyes", heart="heart", blood="blood and vessels", bones="bones", teeth="teeth", muscles="muscles", lungs="lungs", stomach="stomach",
                 pancreas="pancreas", gut="intestines", liver="liver", kidneys="kidneys", skin="skin")
ENERGY_NUTRIENTS = ("carbs", "fat", "protein")
