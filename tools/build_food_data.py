"""Extracts the app's food composition table from USDA SR28 (public domain). No value is typed by hand.

Usage: python build_food_data.py <folder with FOOD_DES.txt NUT_DATA.txt WEIGHT.txt> <foods.json>
Only the food choice, tags and aliases below are authored; every nutrient and serving weight is read from USDA.
"""
import json, re, sys
SRC, OUT = sys.argv[1], sys.argv[2]
NUT = {"208":"kcal","203":"protein","205":"carbs","204":"fat","291":"fiber","269":"sugars","606":"sat_fat","307":"sodium",
       "301":"calcium","303":"iron","304":"magnesium","306":"potassium","309":"zinc","320":"vitamin_a","401":"vitamin_c",
       "328":"vitamin_d","323":"vitamin_e","418":"vitamin_b12","417":"folate","415":"vitamin_b6","430":"vitamin_k"}
# id | NDB no | name | group | USDA measure regex | multiplier | tags | cook(1)/raw(0) | meals BLDS | 3D model | colour | aliases
CAT = r"""
egg|01129|Eggs (boiled)|protein|^large|2|egg|1|BLD|@egg|#f5e6c8|eggs,boiled egg,hard boiled eggs,egg
milk|01077|Whole milk|dairy|^cup|1|dairy|0|BS|carton|#f4f7fa|milk,cow milk
yogurt|01116|Plain yogurt|dairy|container|1|dairy|0|BS|bowl|#fbfaf3|yoghurt,yogurt,plain yoghurt
cheese|01009|Cheddar cheese|dairy|^oz$|1|dairy|0|BLS|cheeseCut|#f4b63f|cheese,cheddar
chicken|05064|Chicken breast (roasted)|protein|^breast, bone|1|meat|1|LD|turkey|#d49a5b|chicken,grilled chicken,roast chicken,chicken breast
beef|23568|Beef patty (broiled)|protein|^oz|1|meat|1|LD|meatPatty|#7a4530|beef,ground beef,minced beef,steak,meat
goat|17169|Goat meat (roasted)|protein|^oz|1|meat|1|LD|meatCooked|#8a4b32|goat,goat meat,brochette
beef_liver|13326|Beef liver (braised)|protein|^slice|1|meat|1|LD|meatRaw|#6d2f2a|liver,ox liver
tilapia|15262|Tilapia (cooked)|protein|^fillet|1|fish|1|LD|fish|#9fb4bf|tilapia,fish,grilled fish,fried fish
salmon|15237|Salmon (cooked)|protein|^oz|1|fish|1|LD|@fillet|#f08a62|salmon
sardines|15088|Sardines (canned)|protein|can|1|fish|0|BLD|can|#9aa7b1|sardine,tinned sardines
tuna|15184|Tuna (canned in water)|protein|^oz|1|fish|0|LD|canSmall|#d9a79a|tuna,tinned tuna
shrimp|15271|Shrimp (cooked)|protein|^oz|1|shellfish|1|LD|bowl|#f19a7a|prawns,shrimps,prawn
kidney_beans|16028|Kidney beans (boiled)|protein|^cup|1|legume|1|LD|bowl|#7c2a2a|beans,red beans,kidney bean,bean
black_beans|16015|Black beans (boiled)|protein|^cup|1|legume|1|LD|bowl|#2b2430|black bean
lentils|16070|Lentils (boiled)|protein|^cup|1|legume|1|LD|bowl|#9a6b3a|lentil,dal,daal
chickpeas|16057|Chickpeas (boiled)|protein|^cup|1|legume|1|LD|bowl|#d9b36c|garbanzo,chickpea,garbanzo beans
soybeans|16109|Soybeans (boiled)|protein|^cup|0.5|legume,soy|1|LD|bowl|#d6c27a|soya,soybean,soya beans
soy_milk|16120|Soy milk (unfortified)|protein|^cup|1|soy|0|BS|carton|#efe6cf|soya milk,soymilk
green_peas|11305|Green peas (boiled)|vegetable|^cup|0.5|legume|1|LD|bowl|#6fae3d|peas,pea
peanuts|16390|Peanuts (dry-roasted)|nuts|^oz$|1|nuts|0|S|bowl|#c08a4d|groundnuts,groundnut,peanut
peanut_butter|16398|Peanut butter|nuts|tbsp|1|nuts|0|BS|peanutButter|#b9783a|groundnut paste
almonds|12061|Almonds|nuts|^oz|1|nuts|0|S|bowl|#a8703c|almond,nuts
cashews|12085|Cashew nuts|nuts|^oz|1|nuts|0|S|bowl|#e4cfa3|cashew
sunflower_seeds|12036|Sunflower seeds|nuts|^cup$|0.25||0|S|bowl|#8d8778|sunflower seed
pumpkin_seeds|12014|Pumpkin seeds|nuts|^oz|1||0|S|bowl|#7f8f4e|pumpkin seed
chia|12006|Chia seeds|nuts|^oz|0.5||0|BS|bowl|#5b5550|chia seed
white_rice|20045|White rice (cooked)|grain|^cup|1||1|LD|bowl|#fbfbf6|rice,plain rice,boiled rice
brown_rice|20037|Brown rice (cooked)|grain|^cup|1||1|LD|bowl|#c9a877|wholegrain rice
wholemeal_bread|18075|Whole-wheat bread|grain|^slice|2|gluten|0|BLS|loafBaguette|#b98046|brown bread,whole wheat bread,wholemeal bread
white_bread|18069|White bread|grain|^slice|2|gluten|0|BLS|bread|#e9cf9f|bread,toast,sliced bread
pasta|20121|Pasta (cooked)|grain|^cup|1|gluten|1|LD|bowl|#eccb74|spaghetti,macaroni,noodles
oats|20038|Oats (dry)|grain|^cup|0.33||1|B|bowlCereal|#dcc395|oatmeal,porridge,rolled oats,oat
maize_flour|20320|Maize flour (dry, for ugali)|grain|^cup|0.5||1|LD|bowl|#f7f0d6|ugali,posho,sadza,cornmeal,maize meal,kawunga,maize porridge
sweet_corn|11168|Sweet corn (boiled)|vegetable|^cup|0.5||1|LDS|corn|#f5c531|corn,maize,maize cob
millet|20032|Millet (cooked)|grain|^cup|1||1|BLD|bowl|#e3c56b|millet porridge
quinoa|20137|Quinoa (cooked)|grain|^cup|1||1|LD|bowl|#e6d8b3|
sorghum|20067|Sorghum grain (dry)|grain|^cup|0.25||1|BLD|bowl|#b7815a|sorghum porridge
potatoes|11365|Potatoes (boiled)|starchy|^potato|1||1|LD|@potato|#d8b377|potato,irish potatoes,irish potato,boiled potato
sweet_potato|11510|Sweet potato (boiled)|starchy|^medium|1||1|BLD|@sweetpotato|#c9683c|sweet potatoes
cassava|11134|Cassava (raw weight)|starchy|^cup|0.5||1|LD|@cassava|#8a5a3c|manioc,yuca,cassava root
yam|11602|Yam (boiled)|starchy|^cup|1||1|LD|@cassava|#6d4a33|yams
plantain|09278|Plantain (cooked)|starchy|^cup slices|1||1|LD|banana|#d9b13b|plantains,matoke,cooking banana,ibitoke
spinach|11457|Spinach (raw)|vegetable|^cup|2|leafy|0|LD|salad|#3f8a3a|baby spinach
amaranth|11004|Amaranth leaves (cooked)|vegetable|^cup|1|leafy|1|LD|salad|#2f6f35|dodo,amaranth,imbwija,lenga lenga,green vegetables,greens
kale|11234|Kale (cooked)|vegetable|^cup|1|leafy|1|LD|salad|#2d6a3b|sukuma wiki,collards
cabbage|11110|Cabbage (cooked)|vegetable|^cup|2||1|LD|cabbage|#9ccc7a|cabbages,boiled cabbage
broccoli|11090|Broccoli (raw)|vegetable|^cup chopped|1||0|LD|broccoli|#3f8f46|
cauliflower|11135|Cauliflower (raw)|vegetable|^cup|1||0|LD|cauliflower|#f1ecd9|
carrot|11124|Carrots (raw)|vegetable|^medium|1||0|LDS|carrot|#f0812b|carrots
tomato|11529|Tomato (raw)|vegetable|^medium|1||0|BLD|tomato|#e23b2e|tomatoes
onion|11282|Onion (raw)|vegetable|^small|1||0|LD|onion|#c98bb0|onions
bell_pepper|11821|Red bell pepper (raw)|vegetable|^medium|1||0|LD|paprika|#d8342c|sweet pepper,capsicum,green pepper,bell peppers
cucumber|11205|Cucumber (raw)|vegetable|^cup|2||0|LDS|@cucumber|#4f8f3e|cucumbers
mushrooms|11260|Mushrooms (raw)|vegetable|^cup, p|1||0|LD|mushroom|#e4d5bf|mushroom
eggplant|11210|Eggplant (cooked)|vegetable|^cup|1||1|LD|eggplant|#5b2f73|aubergine,intoryi
pumpkin|11423|Pumpkin (cooked)|vegetable|^cup|1||1|LD|pumpkinBasic|#ea8a2f|
okra|11279|Okra (cooked)|vegetable|^cup|1||1|LD|@okra|#5f9a45|lady fingers
beetroot|11081|Beetroot (boiled)|vegetable|^cup|1||1|LD|beet|#8f1f4b|beets,beet
lettuce|11251|Romaine lettuce (raw)|vegetable|^cup|2|leafy|0|LD|salad|#7fbf4d|salad leaves,lettuces
banana|09040|Banana|fruit|^medium|1||0|BS|banana|#f6d23c|bananas,ripe banana
apple|09003|Apple (with skin)|fruit|^medium|1||0|BS|apple|#d63a34|apples
orange|09200|Orange|fruit|^fruit|1||0|BS|orange|#f59324|oranges
mango|09176|Mango|fruit|^cup|1||0|BS|@mango|#f2a53a|mangoes,mangos
avocado|09037|Avocado|fruit|^avocado|0.5||0|BLDS|@avocado|#8fbf55|avocados,avocadoes
pineapple|09266|Pineapple|fruit|^cup, chunks|1||0|BS|pineapple|#e6b530|pineapples
papaya|09226|Papaya|fruit|^cup 1|1||0|BS|@mango|#f08c42|pawpaw,papayas
watermelon|09326|Watermelon|fruit|^cup, diced|1||0|BS|watermelon|#e5474b|water melon
strawberry|09316|Strawberries|fruit|^cup, w|1||0|BS|strawberry|#e0323c|strawberries
grapes|09132|Grapes|fruit|^cup|0.5||0|BS|grapes|#7c4b9b|grape
guava|09139|Guava|fruit|^fruit|1||0|BS|@guava|#a9cf6a|guavas
passion_fruit|09231|Passion fruit|fruit|^fruit|2||0|BS|@passion|#5a2f55|passionfruit,maracuja
pear|09252|Pear|fruit|^medium|1||0|BS|pear|#b9cf4a|pears
lemon|09150|Lemon|fruit|^fruit \(2-1/8|1||0|S|lemon|#f4dc3b|lemons
olive_oil|04053|Olive oil|fat|^tablespoon|1||0|LD|bottleOil|#a9a43a|oil,cooking oil
butter|01001|Butter (salted)|fat|^tbsp|1|dairy|0|B|cheese|#f7dc7a|margarine
honey|19296|Honey|sweet|^tbsp|1|animal|0|B|honey|#e39a21|
sugar|19335|Sugar|sweet|^tsp$|1||0|S|bowl|#ffffff|table sugar
dark_chocolate|19904|Dark chocolate (70-85%)|sweet|^oz|1||0|S|chocolate|#4a2a1c|chocolate
cola|14148|Cola (regular)|sweet|^fl oz|12||0|S|sodaCan|#b3202a|coke,soda,fanta,soft drink,coca cola
fries|21138|French fries|fast_food|^serving medium|1||1|LD|fries|#eebf4d|chips,fried potatoes,french fry
pizza|21301|Cheese pizza (thin crust)|fast_food|^slice|2|dairy,gluten|1|LD|pizza|#e7a53d|
burger|21107|Hamburger|fast_food|^sand|1|meat,gluten|1|LD|burger|#b9732f|burgers,cheeseburger
"""
def rows(fn, enc="latin1"):
    for l in open(f"{SRC}/{fn}", encoding=enc): yield l.rstrip("\r\n").replace("~", "").split("^")
des = {r[0]: r[2] for r in rows("FOOD_DES.txt")}
cat = [l.split("|") for l in CAT.strip().splitlines()]
want = {c[1] for c in cat}
nut, wt = {}, {}
for r in rows("NUT_DATA.txt"):
    if r[0] in want and r[1] in NUT: nut.setdefault(r[0], {})[NUT[r[1]]] = float(r[2])
for r in rows("WEIGHT.txt"):
    if r[0] in want: wt.setdefault(r[0], []).append((float(r[2]), r[3], float(r[4])))
foods = []
for fid, ndb, name, group, rx, mult, tags, cook, meals, model, colour, alias in cat:
    if ndb not in des: print("MISSING", fid, ndb); continue
    ms = [w for w in wt.get(ndb, []) if re.search(rx, w[1], re.I)]
    if not ms: print("NO MEASURE", fid, des[ndb], wt.get(ndb)); continue
    amt, unit, g = ms[0]; mult = float(mult)
    n = nut[ndb]; missing = [k for k in NUT.values() if k not in n]
    qty = amt * mult
    foods.append(dict(id=fid, ndb=ndb, name=name, usda_name=des[ndb], group=group, tags=[t for t in tags.split(",") if t],
        needs_cooking=cook == "1", meals=[{"B":"breakfast","L":"lunch","D":"dinner","S":"snack"}[m] for m in meals],
        serving_g=round(g * mult, 1), serving_label=f"{qty:g} {unit}".replace(", NS as to Florida or California", ""), unit_g=round(g/amt, 2),
        measures=[[w[1], round(w[2]/w[0], 2)] for w in wt[ndb]],
        model=model, color=colour, aliases=[a for a in alias.split(",") if a],
        per100=n, not_reported=missing))
json.dump(foods, open(OUT, "w"), indent=1, ensure_ascii=False)
for f in foods: print(f["id"], "|", f["usda_name"][:60], "|", f["serving_label"], f["serving_g"], "g |", f["per100"]["kcal"], f["not_reported"] or "")
print(len(foods), "foods")
