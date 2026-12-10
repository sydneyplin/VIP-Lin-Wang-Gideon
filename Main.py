from m_input import m_input
from grade_check import grade_check
from price_finder import price_finder_m
from costs import costs
from pyhigh import get_elevation
import matlab.engine
import os
from geopy.geocoders import Nominatim # documentation source: https://geopy.readthedocs.io/en/stable/
import matplotlib.pyplot as plt
import numpy as np
import geopandas as gpd
from find_state import find_st
from plant_quantity import plant_growth
import pandas as pd
import calendar
import datetime as dt


# accept user inputs
location = input("Location of existing land (city, state or latitude, longitude): ")
use_land = float(input("Amount of usable land for installation (acres): "))
w_crops = input("Would you like crops to be planted with the solar installation (y/n)? ")
budget = float(input("What is your budget ($)? "))


# classify size of farm based on: https://www.canr.msu.edu/news/small_medium_large_does_farm_size_really_matter
# sources: https://www.chicagoindustrial.com/blog/essential-equipment-for-maintaining-a-farm/
# https://ibtinc.com/learn/types-industrial-equipment-agriculture-industry/ 
# https://forums.yesterdaystractors.com/threads/which-combine-for-200-acres.510745/
# row width
# look in to active purdue research into equipment design
if use_land < 100.00:
    #xsmall
    # 1440 or 1460 CIH Axial Flow --> combines to make space for
    width = 1.2 * 4
elif use_land < 231.00:
    #small
    # 815 diesel
    width = 1.2 * 4
elif use_land < 1421.00:
    #medium
    # 9600 combine
    # https://www.thecombineforum.com/threads/jd-combine-size-for-a-1-000-acre-farm.266113/?utm_source=google&utm_medium=organic
    width = 1.2 * 6
elif use_land < 2086.00:
    #large
    # https://www.thecombineforum.com/threads/acres-per-harvester.21892/
    width = 1.2 * 6
else:
    # xlarge
    width = 1.2 * 8

# approximation based on 
length_rows = (use_land * 4046.86) ** 0.5

# getting coordinates from city
index_com = location.find(',')
index_space = location.find(' ')

try:    
    latitude = float(location[0:index_com])
    if index_space > index_com:
        longitude = float(location[index_space + 1:len(location) - 1])
    else:
        longitude = float(location[index_com + 1:len(location) - 1])
except:
    geolocator = Nominatim(user_agent="Google Maps")
    location = geolocator.geocode(location)
    latitude = location.latitude
    longitude = location.longitude

# elevation sensor concerns - checking for grade changes
greatest_grade = grade_check(latitude, longitude, use_land)

# elevation input parameter
elevation = get_elevation(lat = latitude, lon = longitude)

# pass user inputs to AgPV assistant for energy and power calculations

eng = matlab.engine.start_matlab()

try:
    eng.eval("clc;", nargout=0)
    eng.eval("clear all;", nargout=0)
    eng.eval("close all;", nargout=0)

    pvmaps_dir = os.path.abspath('pvmaps')
    eng.addpath(pvmaps_dir, nargout=0)

    print("Packaging input...")
    input_struct = eng.initiate()
    imput_struct = m_input(input_struct, latitude, longitude, width)

    print("Running simulation...")
    results = eng.simulate(input_struct)

except Exception as e:
    print(f"An error occurred during execution: {e}")

finally:
    print("Shutting down MATLAB engine...")
    eng.quit()
# read outputs from AgPV assistant

number_rows = use_land / length_rows
total_length = number_rows * length_rows

expense = costs(use_land)

print("Total Installation Cost: ")
print(expense['TCI'])
print("Annual Operating Cost: ")
print(expense['OM'])

one_year = budget - expense['TCI'] - expense['OM']
state_letters = find_st(latitude, longitude)
print("With your budget, after installation and 1 year of operation, $" + str(one_year) + " will be remaining.")
annual_yield = 0
for i in range(0, 12):
    annual_yield = annual_yield + results['monthly_yield'][0][i]
price_buyback = price_finder_m(state_letters, annual_yield * float(total_length) * 2 * float(1 / width), use_land)
print("You will generate " + str(annual_yield) + "kWh of energy per year.")
print("Your solar energy will generate " + str(price_buyback) + " per year in revenue if sold back to utilities.")

months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
monthly_yield = [0] * len(months)
for i in range(0, len(months)):
    monthly_yield[i] = results['monthly_yield'][0][i] * float(total_length) * 2 * float(1 / width)

plt.figure(figsize=(12, 5))
plt.bar(months, monthly_yield, width=0.5, color = "gold")
plt.title("Monthly Yield")
plt.xlabel("Months")
plt.ylabel("kWh")
plt.show()

radiation=np.zeros((12,101))
for i in range(0,12):
    temp=np.asarray(results['simdat'][i]['groundlight'])
    radiation[i,:]=temp.sum(axis=0)

#radiation=np.asarray(results['simdat'][0]['groundlight'])
rad_t = radiation.T
plt.figure(figsize=(6, 6))
plt.imshow(rad_t, aspect = 'auto', cmap = 'viridis', interpolation = 'nearest')
plt.colorbar(label='Radiation')
plt.title('Irradiation Visualization Throughout the Year')
plt.xlabel('Months')
plt.ylabel('Irradiation Between Two Rows of Panels (kWh / day)')
plt.tight_layout()
plt.show()

year = 2025

monthly_mean = radiation.mean(axis=1)            # shape (12,)
days_in_month = np.array([calendar.monthrange(year, m)[1] for m in range(1, 13)])
daily_kwh = monthly_mean / days_in_month     # kWh/m2/day
daily_joules = daily_kwh * 3.6e6
dates = pd.date_range(f"{year}-01-01", f"{year}-12-31")
irrad = pd.Series([daily_joules[d.month - 1] for d in dates], index=dates)

if w_crops == "y" or w_crops == "Y":
    total_plant_TWSO = plant_growth(dt.date(2025, 1, 1),dt.date(2025, 4, 1),dt.date(2025, 12, 31), latitude, longitude, "sweetpotato", "Sweetpotato_VanHeemst_1988", irrad)
    plant_areas = use_land - (number_rows * length_rows * 1 * 0.000247105)
    plant_area_hec = plant_areas * 0.404686 
    market_rate = 1.24            # https://www.selinawamucii.com/insights/prices/united-states-of-america/sweet-potatoes/
    print("The total usable plant weight produced is " + str(total_plant_TWSO * 0.46) + "kg.")
    value_plants = total_plant_TWSO * 0.46 * market_rate * plant_area_hec      # https://journalissues.org/wp-archive/ijapr/wp-content/uploads/sites/5/2018/07/Nwankwo-et-al.pdf

    print("The total value of your plant production will be $" + str(value_plants) + ".")

revenue = [0] * 10
revenue[0] = budget - expense['TCI']
for i in range (1, 10):
    revenue[i] = revenue[i-1] - expense['OM'] + value_plants + price_buyback
    #print(expense['OM'])
    #print(value_plants + price_buyback)

plt.figure(figsize=(12, 5))
plt.bar([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], revenue, width=0.5, color = "gold")
plt.title("Cumulative Profit, Plant Growth Only")
plt.xlabel("Years After Construction")
plt.ylabel("Profit ($)")
plt.show()

print("Total Cumulative Profit, Year 10: " + str(revenue[9]))