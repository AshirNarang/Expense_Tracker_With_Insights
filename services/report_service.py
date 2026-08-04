import database

CATEGORIES = [
    "Food",
    "Transport",
    "Shopping",
    "Misc"
    ]

def report_filter(id_min,id_max,date_from,date_to,categories,amount_min,amount_max,description,sort):
    return database.dynamic_search(id_min,id_max,date_from,date_to,categories,amount_min,amount_max,description,sort)

def get_report(id):
    return database.get_details(id)