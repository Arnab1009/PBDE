# Import libraries
import pandas as pd
import pyreadstat

# Initialize file path
data_dir = './Data'
pbde_file = data_dir + '/L28PBE_C.xpt'
mcq_file = data_dir + '/MCQ_C.xpt'
demo_file = data_dir + '/DEMO_C.xpt'

# Load data
print("Loading data")
pbde_df, _ = pyreadstat.read_xport(pbde_file)
mcq_df, _ = pyreadstat.read_xport(mcq_file)
demo_df, _ = pyreadstat.read_xport(demo_file)

# Filter thyroid cancer cases from MCQ data Seq no, MCQ220 and MCQ230A
# MCQ220 refers to the equstion: Ever told you had cancer or malignancy?
# MCQ230A refers to the equstion: What kind of cancer was it?
mcq_df = mcq_df[['SEQN', 'MCQ220', 'MCQ230A']]

# Create new thyroid cancer column in MCQ data if MCQ220 = 1 and MCQ230A = 16 and create a new dataframe from it
print("Identifying thyroid cancer cases and creating cancer dataframe")
mcq_df["Thyroid_Cancer"] = mcq_df.apply(lambda row: 'Yes' if (row['MCQ220'] == 1 and row['MCQ230A'] == 16) else 'No', axis=1)
cancer_df = mcq_df[["SEQN", "Thyroid_Cancer"]]

# Filter demographic data - Age, Gender, Ethnicity
demo_df = demo_df[['SEQN', 'RIDAGEYR', 'RIAGENDR', 'RIDRETH1']]

# Merge datasets
print("Merging datasets")
merged_df = pd.merge(pbde_df, demo_df, on="SEQN", how="inner")
merged_df = pd.merge(merged_df, cancer_df, on="SEQN", how="inner")

# Rename demographic columns
print("Renaming columns and mapping values")
merged_df.rename(columns={
    'RIDAGEYR': 'Age',
    'RIAGENDR': 'Gender',
    'RIDRETH1': 'Ethnicity'
}, inplace=True)

# Map Gender and Race codes to readable labels
gender_map = {1: 'Male', 2: 'Female'}
race_map = {
    1: 'Mexican American',
    2: 'Other Hispanic',
    3: 'Non-Hispanic White',
    4: 'Non-Hispanic Black',
    5: 'Other Race - Including Multi-Racial'
}

merged_df['Gender'] = merged_df['Gender'].map(gender_map)
merged_df['Ethnicity'] = merged_df['Ethnicity'].map(race_map)

# Export data to csv
print("Export Initiated")
export_file = data_dir + "/NHANES_PBDE_Thyroid_Cancer_2003_2004.csv"
merged_df.to_csv(export_file, index=False)
print(f"\nDataset preparation complete! File saved at: {export_file}")