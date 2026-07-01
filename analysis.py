import pandas as pd
import numpy as np

df = pd.read_csv("marketing_campaign_data.csv")
dict_df = pd.read_csv("marketing_data_dictionary.csv")

print("Shape:", df.shape)
print("\nFirst 3 rows:\n", df.head(3))
print("\nData types:\n", df.dtypes)

df.columns = df.columns.str.strip()

df["Dt_Customer"] = pd.to_datetime(df["Dt_Customer"])

reference_date = pd.Timestamp("2024-01-01")

df["Age"] = 2024 - df["Year_Birth"]
df["Customer_Tenure"] = (reference_date - df["Dt_Customer"]).dt.days
df["Total_Spend"] = (df["MntWines"] + df["MntFruits"] + df["MntMeatProducts"] +
                     df["MntFishProducts"] + df["MntSweetProducts"] + df["MntGoldProds"])
df["Total_Purchases"] = (df["NumWebPurchases"] + df["NumCatalogPurchases"] +
                          df["NumStorePurchases"] + df["NumDealsPurchases"])
df["Children"] = df["Kidhome"] + df["Teenhome"]

print("\nAge range before:", df["Age"].min(), "-", df["Age"].max())
print("Income range before:", df["Income"].min(), "-", df["Income"].max())

df = df[(df["Age"] >= 18) & (df["Age"] <= 90)]

Q1 = df["Income"].quantile(0.25)
Q3 = df["Income"].quantile(0.75)
IQR = Q3 - Q1
df = df[(df["Income"] >= Q1 - 1.5 * IQR) & (df["Income"] <= Q3 + 1.5 * IQR)]

print("\nAge range after:", df["Age"].min(), "-", df["Age"].max())
print("Income range after:", df["Income"].min(), "-", df["Income"].max())
print("\nFinal shape:", df.shape)

spend_90th = df["Total_Spend"].quantile(0.90)

df["Seg_HighIncome"]      = (df["Income"] > 75000).astype(int)
df["Seg_YoungCustomer"]   = (df["Age"] < 30).astype(int)
df["Seg_CampResponder"]   = (df["Response"] == 1).astype(int)
df["Seg_HighWebEngage"]   = (df["NumWebVisitsMonth"] > 5).astype(int)
df["Seg_FamilyCustomer"]  = (df["Children"] > 0).astype(int)
df["Seg_HighSpender"]     = (df["Total_Spend"] > spend_90th).astype(int)

print("\nSegmentation counts:")
seg_cols = ["Seg_HighIncome","Seg_YoungCustomer","Seg_CampResponder",
            "Seg_HighWebEngage","Seg_FamilyCustomer","Seg_HighSpender"]
print(df[seg_cols].sum())

df.to_csv("cleaned_data.csv", index=False)
print("\n✅ Cleaned data saved!")