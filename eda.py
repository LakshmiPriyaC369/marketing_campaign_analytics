import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("cleaned_data.csv")

sns.set_theme(style="whitegrid")

plt.figure(figsize=(8, 4))
sns.histplot(df["Age"], bins=30, kde=True, color="steelblue")
plt.title("Age Distribution of Customers")
plt.xlabel("Age")
plt.tight_layout()
plt.savefig("plot_age_dist.png")
plt.close()

plt.figure(figsize=(8, 4))
sns.histplot(df["Income"], bins=30, kde=True, color="darkorange")
plt.title("Income Distribution")
plt.xlabel("Income")
plt.tight_layout()
plt.savefig("plot_income_dist.png")
plt.close()

plt.figure(figsize=(8, 4))
sns.histplot(df["Total_Spend"], bins=30, kde=True, color="mediumseagreen")
plt.title("Total Spend Distribution")
plt.xlabel("Total Spend")
plt.tight_layout()
plt.savefig("plot_spend_dist.png")
plt.close()

spend_cols = ["MntWines","MntFruits","MntMeatProducts",
              "MntFishProducts","MntSweetProducts","MntGoldProds"]
avg_spend = df[spend_cols].mean().sort_values(ascending=False)

plt.figure(figsize=(8, 4))
avg_spend.plot(kind="bar", color="slateblue")
plt.title("Average Spend by Product Category")
plt.ylabel("Avg Spend")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig("plot_category_spend.png")
plt.close()

resp_edu = df.groupby("Education")["Response"].mean().sort_values(ascending=False)

plt.figure(figsize=(8, 4))
resp_edu.plot(kind="bar", color="tomato")
plt.title("Campaign Response Rate by Education")
plt.ylabel("Response Rate")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig("plot_response_education.png")
plt.close()

plt.figure(figsize=(8, 4))
sns.scatterplot(data=df.sample(2000, random_state=42),
                x="Income", y="Total_Spend", alpha=0.4, color="teal")
plt.title("Income vs Total Spend")
plt.tight_layout()
plt.savefig("plot_income_vs_spend.png")
plt.close()

channel_cols = ["NumWebPurchases","NumCatalogPurchases",
                "NumStorePurchases","NumDealsPurchases"]
avg_channels = df[channel_cols].mean().sort_values(ascending=False)

plt.figure(figsize=(8, 4))
avg_channels.plot(kind="bar", color="cornflowerblue")
plt.title("Average Purchases by Channel")
plt.ylabel("Avg Purchases")
plt.xticks(rotation=20)
plt.tight_layout()
plt.savefig("plot_channels.png")
plt.close()

df["Income_Band"] = pd.cut(df["Income"],
                            bins=[0, 30000, 60000, 90000, 200000],
                            labels=["Low", "Mid", "High", "Very High"])

resp_income = df.groupby("Income_Band", observed=True)["Response"].mean()

plt.figure(figsize=(8, 4))
resp_income.plot(kind="bar", color="mediumpurple")
plt.title("Response Rate by Income Band")
plt.ylabel("Response Rate")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("plot_response_income.png")
plt.close()

print("✅ All EDA plots saved!")