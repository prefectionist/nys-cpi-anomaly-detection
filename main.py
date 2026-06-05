# NYC Metro BLS CPI Anomaly Flagging, NYC Metro, 2019 to 2024

# Imports
import pandas as pd
import requests
import yaml
from dotenv import load_dotenv
import os
import json
import matplotlib
matplotlib.use('Agg') # avoid Qt errors
import matplotlib.pyplot as plt

# Industry-standard separation of sensitive data
load_dotenv()
api_key = os.getenv("BLS_API_KEY")
if not api_key:
    raise EnvironmentError("BLS_API_KEY env variable not set. Copy .env.example to .env and add your key.")

# Import configs
with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

# Create API POST payload
payload = {
    "seriesid": config['bls-series'],
    "startyear": config['startyear'],
    "endyear": config['endyear'],
    "registrationkey": api_key
}
headers = {'Content-type': 'application/json'}

# Request BLS CPI payload
response = requests.post(
    config['bls-cpi-base-endpoint'],
    json=payload,
    headers=headers
)
# parse JSON list/dict
cpi_data = json.loads( response.content )

# Data cleaning of payload to put in dataframe
records = []
for series in cpi_data['Results']['series']:    
    # Get series ID
    series_id = series['seriesID']

    '''
    Separate US and NY geographies in separate DFs
    Original BLS `series_title` values
    'U.S. city average' => 'US'
    'New York-Newark-Jersey City, NY-NJ-PA' => 'NY'
    '''
    geography = 'US' if '0000' in series_id else 'NY'
    
    for item in series['data']:
        # Not using annual averages; skip.
        if item['period'] == 'M13':
            continue
        # Skip records with missing values (BLS uses '-' as null placeholder)
        if item['value'] == '-':
            continue
        
        # Processing footnotes for data fidelity
        footnotes = item['footnotes'][0].get('text', '') if item['footnotes'] != [{}] else ''

        # Map the series data to a record. Mostly typecasting data cleaning.
        records.append({
            'series_id':  series_id,
            'geography':  geography,
            'item_code':  series_id[8:],            # everything after prefix+area
            'year':       int(item['year']),        # cast to INT
            'period':     item['period'],           # M01–M12
            'month':      int(item['period'][1:]),  # integer month
            'value':      float(item['value']),
            'footnotes':  footnotes
        })

# Create dataframe
df = pd.DataFrame(records)

# Add BLS item names to DF
item_names = config['bls-items']
df['item_name'] = df['item_code'].map(item_names)

# Computing YoY percentage changes
df = df.sort_values(['series_id', 'year', 'month']).reset_index(drop=True)
df['yoy_pct_change'] = (
    df.groupby('series_id')['value'].pct_change(12)
)
# Drop 2018, as it was used only to get inital 2019 YoY percentage change
df = df[df['year'] >= 2019].reset_index(drop=True)

# Pivot YoY values by geography
pivot = df.pivot_table(
    index = ['year', 'month', 'item_code', 'item_name'],
    columns = 'geography',
    values = 'yoy_pct_change'
).reset_index()

# Calculate US <=> NY YoY % change divergence. Flag any price gouging anomalies
pivot.columns.name = None
pivot['yoy_divergence'] = pivot['NY'] - pivot['US']
pivot['flagged'] = pivot['yoy_divergence'] > config['price-gouge-percentage-threshold']

# Function to create vizualizations for analysis
def plot_item( df, item_code, item_name, threshold):
    """
    Plot CPI YoY percent changes for US and NY Metro for a single CPI item.
    Highlights periods where percentage divergence exceeds NY OAG price gouging threshold.
    """
    # Pull rows for the item_code only to new dataframe
    item_data = df[df['item_code'] == item_code].copy()

    # Build a date column for clean x -axis
    item_data['date'] = pd.to_datetime(
        item_data[['year', 'month']].assign(day=1)
    )
    item_data = item_data.sort_values('date')

    fig, ax = plt.subplots(figsize=(12, 5))

    # Plot the YoY divergence for each geography
    ax.plot(
        item_data['date'], item_data['US'],
        label = 'US National',
        color = 'steelblue',
        linewidth = 1.5)
    ax.plot(
        item_data['date'], item_data['NY'],
        label = 'NY Metro',
        color = 'orangered',
        linewidth = 1.5)

    # 10% 'price gouge' threshold line.
    ax.axhline(
        y = config['price-gouge-percentage-threshold'],
        color = 'indianred',
        linewidth = 1,
        linestyle = '--',
        label = '10% Threshold'
    )

    # YoY divergence shading
    ax.fill_between(
        item_data['date'],
        item_data['US'],
        item_data['NY'],
        where = item_data['NY'] > item_data['US'],
        alpha = 0.15,
        color = 'orangered',
        label = 'NY above US')

    ax.fill_between(
        item_data['date'],
        item_data['US'],
        item_data['NY'],
        where = item_data['NY'] <= item_data['US'],
        alpha = 0.15,
        color = 'steelblue',
        label = 'NY below US')

    ax.yaxis.set_major_formatter(
        matplotlib.ticker.PercentFormatter( xmax=1, decimals=1 ) )
    ax.legend( loc = 'upper left', fontsize=9 )

    ax.set_title( f'CPI Year-Over-Year Change: {item_name}' )
    ax.set_ylabel( 'YoY % Change' )
    ax.set_xlabel( 'Month/Year' )

    plt.tight_layout()
    plt.savefig( f'{config['output_path']}cpi_{item_code.lower()}_{item_name.lower()}.png', dpi=150)
    plt.close()

## Loop through item codes and generate graphs.
for item_code, item_name in config['bls-items'].items():
    plot_item(pivot, item_code, item_name, config['price-gouge-percentage-threshold'])

'''
# Validation checks to confirm 'flagged' periods and max/min divergency period data.
# Identify any flagged periods in a separate data frame. Enumerate anomalies/outliers
print(pivot[pivot['flagged'] == True][['year','month','item_code','item_name','NY','US','yoy_divergence']])
print(f"Total flagged periods: {pivot['flagged'].sum()}")

# Identify maximum and minimum YoY % divergence in any of the items
print(pivot.loc[pivot['yoy_divergence'].idxmax(), 
    ['year','month','item_code','item_name','NY','US','yoy_divergence']])
print(pivot.loc[pivot['yoy_divergence'].idxmin(), 
    ['year','month','item_code','item_name','NY','US','yoy_divergence']])
'''