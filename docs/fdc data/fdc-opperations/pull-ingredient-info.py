import json

INPUTFILE = 'C:\\Users\\lilah\\Documents\\data\\FoodData_Central_sr_legacy_food_json_2018-04\\FoodData_Central_sr_legacy_food_json_2018-04.json'
OUTPUTFILE = 'D:\\code\\middleware-layer\\fdc data\\LEGACY_FOOD_POP_DATA.json'


def pull_details(INPUTFILE, OUTPUTFILE):
    with open(INPUTFILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    Legacy_foods = []
    for item in data['SRLegacyFoods']:
        food_info = {
            'description': item.get('description', ''),
            'foodClass': item.get('foodClass', ''),
            'ndbNumber': item.get('ndbNumber', ''),
            'fdcId': item.get('fdcId', ''),
            'dataType': item.get('dataType', ''),
            'foodCategory': item.get('foodCategory', {}).get('description', '')
        }
        Legacy_foods.append(food_info)

    with open(OUTPUTFILE, 'w', encoding='utf-8') as f:
        json.dump({'SRLegacyFoods': Legacy_foods}, f, indent=4)

print("Pulling ingredient info from Legacy Food data...")
pull_details(INPUTFILE, OUTPUTFILE)
print(f"Data pulled and saved to {OUTPUTFILE}")