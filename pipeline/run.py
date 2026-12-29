"""Runs the whole pipeline in order:  python pipeline/run.py"""
from clean import clean_orders
from extract import extract_orders, extract_products
from transform import transform

extract_products()
extract_orders()
clean_orders()
transform()
print("done")
