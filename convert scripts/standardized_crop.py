import pandas as pd
import numpy as np

# Read the CSV file
df = pd.read_csv('agriculture_data_complete.csv')

# Define the crop coding system
crop_codes = {
    # Cereals
    'PADDY': 'CER-P1',
    'KHARIF PADDY': 'CER-P2',
    'SUMMER PADDY': 'CER-P3',
    'PRE KHARIF PADDY': 'CER-P4',
    'WHEAT': 'CER-W',
    'MAIZE': 'CER-M',
    'JOWAR': 'CER-J',
    'BAJRA': 'CER-B',
    'RAGI': 'CER-R',
    'SMALL MILLETS': 'CER-S',
    'OTHER CEREALS': 'CER-O',
    'TOTAL CEREALS': 'CER-T',
    
    # Pulses
    'TUR (ARHAR)': 'PUL-T',
    'URAD': 'PUL-U',
    'MOONG': 'PUL-M',
    'GRAM': 'PUL-G',
    'MASUR': 'PUL-S',
    'HORSEGRAM': 'PUL-H',
    'BEANS (PULSES)': 'PUL-O',
    'OTHER PULSES': 'PUL-O',
    'TOTAL PULSES': 'PUL-T',
    
    # Oilseeds
    'GROUNDNUT': 'OIL-G',
    'COCONUT': 'OIL-C',
    'SOYABEAN': 'OIL-S',
    'SESAMUM (TIL)': 'OIL-T',
    'SUNFLOWER': 'OIL-F',
    'SAFFLOWER': 'OIL-A',
    'NIGERSEED': 'OIL-N',
    'RAPESEED & MUSTARD (TORIA/TARAMIRA)': 'OIL-R',
    'LINSEED': 'OIL-L',
    'OIL PALM': 'OIL-P',
    'OTHER OILSEEDS': 'OIL-O',
    'TOTAL OIL SEEDS': 'OIL-T',
    
    # Fibers
    'COTTON': 'FIB-C',
    'JUTE': 'FIB-J',
    'MESTA': 'FIB-M',
    'SUNHEMP': 'FIB-S',
    'OTHER FIBRES': 'FIB-O',
    'TOTAL FIBRES': 'FIB-T',
    
    # Sugar Crops
    'SUGARCANE': 'SUG-S',
    'PALMVRIAH': 'SUG-P',
    'OTHER SUGAR CROPS': 'SUG-O',
    'TOTAL SUGAR CROPS': 'SUG-T',
    
    # Spices
    'PEPPER (BLACK)': 'SPI-P',
    'CHILLIES': 'SPI-C',
    'GINGER': 'SPI-G',
    'TURMERIC': 'SPI-T',
    'CORIANDER': 'SPI-R',
    'TAMARIND': 'SPI-D',
    'CLOVES': 'SPI-V',
    'CINNAMON': 'SPI-N',
    'GARLIC': 'SPI-A',
    'AJWAIN': 'SPI-J',
    'BEETLVINE': 'SPI-B',
    'BAYLEAFS (TEJPATTA)': 'SPI-Y',
    'OTHER CONDI. & SPICES': 'SPI-O',
    'TOTAL SPICES & CONDIMENTS': 'SPI-T',
    
    # Fruits
    'MANGOES': 'FRU-M',
    'ORANGE': 'FRU-O',
    'MOSAMBI': 'FRU-S',
    'LEMON / ACID LIME': 'FRU-L',
    'OTHER CITRUS FRUITS': 'FRU-C',
    'BANANA': 'FRU-B',
    'CHIKU': 'FRU-K',
    'PAPAYA': 'FRU-P',
    'GUAVA': 'FRU-G',
    'CASHEWNUTS': 'FRU-N',
    'JACK FRUIT': 'FRU-J',
    'PINEAPPLE': 'FRU-A',
    'WATERMELON': 'FRU-W',
    'MUSK MELON': 'FRU-U',
    'AONLA (AMLA)': 'FRU-A2',
    'CUSTARD APPLE': 'FRU-C2',
    'JAMUN': 'FRU-J2',
    'TABLE GRAPES': 'FRU-G2',
    'PLUM': 'FRU-P2',
    'SAHATOOT': 'FRU-S2',
    'POMEGRANATE': 'FRU-P3',
    'OTHER FRUITS': 'FRU-O',
    'TOTAL FRUITS': 'FRU-T',
    
    # Vegetables
    'TOMATO': 'VEG-T',
    'CABBAGE': 'VEG-C',
    'BRINJAL': 'VEG-B',
    'LADYS FINGER (BHINDI)': 'VEG-L',
    'PEAS (VEGETABLE) (GREEN)': 'VEG-P',
    'CAULIFLOWER': 'VEG-F',
    'CUCUMBER': 'VEG-U',
    'BOTTLE GOURD (LAUKI)': 'VEG-G',
    'PUMPKIN': 'VEG-P2',
    'BITTER GOURD': 'VEG-B2',
    'BEANS (GREEN)': 'VEG-N',
    'DRUMSTICK': 'VEG-D',
    'GREEN CHILLIES': 'VEG-H',
    'RIDGE GOURD': 'VEG-R',
    'SNAKE GOURD': 'VEG-S',
    'OTHER VEGETABLES': 'VEG-O',
    'OTHER LEAFY VEGETABLE': 'VEG-L2',
    'ALL VEGETABLES': 'VEG-T',
    
    # Tuber Crops
    'POTATO': 'TUB-P',
    'YAM': 'TUB-Y',
    'ELEPHANT FOOT YAM': 'TUB-E',
    'COLOCASIA/ARUM': 'TUB-C',
    'TAPIOCA (CASSAVA)': 'TUB-T',
    'SWEET POTATO': 'TUB-S',
    'ONION': 'TUB-O',
    'CARROT': 'TUB-R',
    'RADISH': 'TUB-D',
    'BEETROOT': 'TUB-B',
    'OTHER TUBER CROP': 'TUB-O2',
    
    # Plantation Crops
    'BETELNUTS (ARECANUTS)': 'PLT-B',
    'CASHEWNUTS': 'PLT-C',
    'RUBBER': 'PLT-R',
    'COCOA': 'PLT-O',
    'COFFEE': 'PLT-F',
    'TEAK': 'PLT-T',
    'OTHER PLANTATION CROPS': 'PLT-O2',
    'TOTAL PLANTATION CROPS': 'PLT-T',
    
    # Fodder Crops
    'GUAR': 'FOD-G',
    'GREEN MANURES': 'FOD-M',
    'OTHER FODDER CROPS': 'FOD-O',
    'FODDER & GREEN MANURES': 'FOD-T',
    
    # Drugs & Narcotics
    'TOBACCO': 'DRU-T',
    'OTHER DRUGS & NARCOTICS': 'DRU-O',
    'TOTAL DRUGS & NARCOTICS': 'DRU-T',
    
    # Floriculture
    'JASMINE': 'FLO-J',
    'ROSE': 'FLO-R',
    'GLADIOLUS': 'FLO-G',
    'MERIGOLD': 'FLO-M',
    'CHRYSANTHEMUM': 'FLO-C',
    'OTHER FLOWERS': 'FLO-O',
    'TOTAL FLORICULTURE CROPS': 'FLO-T',
    
    # Medicinal & Aromatic Plants
    'VANILLA': 'MED-V',
    'ASGANDH': 'MED-A',
    'OTHER MEDICINAL PLANT': 'MED-O',
    'EUCALYPTUS': 'MED-E',
    'OTHER AROMATIC PLANT': 'MED-R',
    'SANDALWOOD': 'MED-S',
    'TOTAL AROMATIC AND MEDICINAL PLANTS': 'MED-T',
    
    # Other Non-Food Crops
    'BAMBOOS': 'OTH-B',
    'MULBERRY CROP': 'OTH-M',
    'SUBABUL': 'OTH-S',
    'CASUARINA': 'OTH-C',
    'OTHER NON-FOOD CROPS': 'OTH-O',
    'TOTAL OTHER NON-FOOD CROPS': 'OTH-T',
    'TOTAL NON-FOOD CROPS': 'OTH-T2',
}

# Create a new DataFrame with original columns plus coded columns
df_coded = df.copy()

# Add coded columns for each crop
for column in df.columns:
    if column in crop_codes:
        # Create a new column with the code
        new_col_name = f"{column}_CODE"
        df_coded[new_col_name] = crop_codes[column]
        
        # Also create a column with code and description
        df_coded[f"{column}_CODED"] = df_coded.apply(
            lambda row: f"{crop_codes[column]}: {row[column]}", axis=1
        )

# Reorder columns to group original and coded versions together
def reorder_columns(df):
    # Keep metadata columns first
    meta_cols = ['State', 'District', 'Tehsil', 'Year', 'Total_Area_Hectares']
    
    # Get all other columns
    other_cols = [col for col in df.columns if col not in meta_cols]
    
    # Group by crop and its codes
    grouped_cols = []
    processed = set()
    
    for col in other_cols:
        if col in processed:
            continue
            
        # Add original column
        if '_CODE' not in col and '_CODED' not in col:
            grouped_cols.append(col)
            processed.add(col)
            
            # Add its coded versions if they exist
            code_col = f"{col}_CODE"
            coded_col = f"{col}_CODED"
            
            if code_col in df.columns:
                grouped_cols.append(code_col)
                processed.add(code_col)
            
            if coded_col in df.columns:
                grouped_cols.append(coded_col)
                processed.add(coded_col)
    
    return meta_cols + grouped_cols

df_coded = df_coded[reorder_columns(df_coded)]

# Save to new CSV file
df_coded.to_csv('agriculture_data_coded.csv', index=False)

# Also create a summary mapping file
summary_df = pd.DataFrame({
    'Original_Crop_Name': list(crop_codes.keys()),
    'Crop_Code': list(crop_codes.values()),
    'Category': [code.split('-')[0] for code in crop_codes.values()],
    'Sub_Type': [code.split('-')[1] for code in crop_codes.values()]
})

summary_df.to_csv('crop_coding_system.csv', index=False)

print("Files created successfully!")
print(f"1. agriculture_data_coded.csv - Data with crop codes")
print(f"2. crop_coding_system.csv - Complete coding system reference")
print(f"\nTotal crops coded: {len(crop_codes)}")
print(f"Categories: {len(summary_df['Category'].unique())}")