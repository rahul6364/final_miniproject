# import pandas as pd
# import matplotlib.pyplot as plt

# # Load your raw dataset (before cleaning)
# df_raw = pd.read_csv("clean_ml_data.csv")   # use your original dataset file

# # Count missing values
# missing_counts = df_raw.isnull().sum()

# # Filter columns that actually have missing values
# missing_counts = missing_counts[missing_counts > 0]

# plt.figure(figsize=(10, 6))
# bars = plt.bar(missing_counts.index, missing_counts.values, color="salmon")

# # Add labels on bars
# for bar in bars:
#     yval = bar.get_height()
#     plt.text(bar.get_x() + bar.get_width()/2, yval + 5, str(yval), 
#              ha='center', fontsize=11, fontweight='bold')

# plt.title("Missing Values Before Data Cleaning", fontsize=14)
# plt.xlabel("Columns", fontsize=12)
# plt.ylabel("Number of Missing Values", fontsize=12)
# plt.xticks(rotation=45)
# plt.grid(axis='y', linestyle='--', alpha=0.5)

# plt.tight_layout()
# plt.savefig("missing_values_before_cleaning.png", dpi=300)
# plt.show()
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("raw_data.csv")

# Example for gender distribution
plt.figure(figsize=(7, 5))
df["gender"].value_counts().plot(kind="bar", color="skyblue")
plt.title("Gender Distribution Before Encoding")
plt.xlabel("Gender")
plt.ylabel("Count")
plt.xticks(rotation=0)
plt.grid(axis='y', linestyle='--', alpha=0.5)
plt.savefig("gender_distribution_before_cleaning.png", dpi=300)
plt.show()
