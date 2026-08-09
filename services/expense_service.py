import database 
import tracker

CATEGORIES = [
    "Food",
    "Transport",
    "Shopping",
    "Misc"
    ]

def get_expense(id):
    return database.get_details(id)

def add_expense(date,category,amount,description):
    database.insert_expense(date,category,amount,description)

def search_expense(id_min,id_max,date_from,date_to,categories,amount_min,amount_max,description,sort):
    return database.dynamic_search(id_min,id_max,date_from,date_to,categories,amount_min,amount_max,description,sort)

def update_expense(id,date,category,amount,description):
    return database.update_details(id,date,category,amount,description)

def delete_expense(id):
    database.delete_details(id)

def get_expenses():
    return database.get_expense()