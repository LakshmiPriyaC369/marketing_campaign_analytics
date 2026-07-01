import pandas as pd
import sqlite3

df = pd.read_csv("cleaned_data.csv")

conn = sqlite3.connect("marketing.db")
cursor = conn.cursor()

cursor.executescript("""
    DROP TABLE IF EXISTS customers;

    CREATE TABLE customers (
        ID                  INTEGER PRIMARY KEY,
        Year_Birth          INTEGER,
        Education           TEXT,
        Marital_Status      TEXT,
        Income              REAL,
        Kidhome             INTEGER,
        Teenhome            INTEGER,
        Dt_Customer         TEXT,
        Recency             INTEGER,
        MntWines            INTEGER,
        MntFruits           INTEGER,
        MntMeatProducts     INTEGER,
        MntFishProducts     INTEGER,
        MntSweetProducts    INTEGER,
        MntGoldProds        INTEGER,
        NumDealsPurchases   INTEGER,
        NumWebPurchases     INTEGER,
        NumCatalogPurchases INTEGER,
        NumStorePurchases   INTEGER,
        NumWebVisitsMonth   INTEGER,
        AcceptedCmp1        INTEGER,
        AcceptedCmp2        INTEGER,
        AcceptedCmp3        INTEGER,
        AcceptedCmp4        INTEGER,
        AcceptedCmp5        INTEGER,
        Response            INTEGER,
        Complain            INTEGER,
        Country             TEXT,
        Age                 INTEGER,
        Customer_Tenure     INTEGER,
        Total_Spend         INTEGER,
        Total_Purchases     INTEGER,
        Children            INTEGER,
        Seg_HighIncome      INTEGER,
        Seg_YoungCustomer   INTEGER,
        Seg_CampResponder   INTEGER,
        Seg_HighWebEngage   INTEGER,
        Seg_FamilyCustomer  INTEGER,
        Seg_HighSpender     INTEGER
    );
""")

df.to_sql("customers", conn, if_exists="replace", index=False)
print("✅ Data loaded into SQLite!")

queries = {

"1. Overall Campaign Response Rate": """
    SELECT 
        ROUND(AVG(Response) * 100, 2) AS response_rate_pct
    FROM customers;
""",

"2. Response Rate by Education": """
    SELECT 
        Education,
        COUNT(*) AS total_customers,
        SUM(Response) AS responders,
        ROUND(AVG(Response) * 100, 2) AS response_rate_pct
    FROM customers
    GROUP BY Education
    ORDER BY response_rate_pct DESC;
""",

"3. Response Rate by Marital Status": """
    SELECT 
        Marital_Status,
        ROUND(AVG(Response) * 100, 2) AS response_rate_pct
    FROM customers
    GROUP BY Marital_Status
    ORDER BY response_rate_pct DESC;
""",

"4. Avg Spend by Country": """
    SELECT 
        Country,
        ROUND(AVG(Total_Spend), 2) AS avg_spend,
        COUNT(*) AS num_customers
    FROM customers
    GROUP BY Country
    ORDER BY avg_spend DESC;
""",

"5. Top Spending Segments": """
    SELECT
        CASE
            WHEN Income > 75000 THEN 'High Income'
            WHEN Age < 30 THEN 'Young'
            WHEN Children > 0 THEN 'Family'
            ELSE 'Other'
        END AS Segment,
        ROUND(AVG(Total_Spend), 2) AS avg_spend,
        COUNT(*) AS num_customers
    FROM customers
    GROUP BY Segment
    ORDER BY avg_spend DESC;
""",

"6. Channel Usage by High vs Low Spenders": """
    SELECT
        CASE WHEN Seg_HighSpender = 1 THEN 'High Spender' ELSE 'Regular' END AS SpenderType,
        ROUND(AVG(NumWebPurchases), 2)     AS avg_web,
        ROUND(AVG(NumCatalogPurchases), 2) AS avg_catalog,
        ROUND(AVG(NumStorePurchases), 2)   AS avg_store,
        ROUND(AVG(NumDealsPurchases), 2)   AS avg_deals
    FROM customers
    GROUP BY SpenderType;
""",

"7. Under-served Segments (High Visits, Low Spend, Low Response)": """
    SELECT 
        Country,
        Education,
        ROUND(AVG(NumWebVisitsMonth), 2) AS avg_web_visits,
        ROUND(AVG(Total_Spend), 2)       AS avg_spend,
        ROUND(AVG(Response) * 100, 2)    AS response_rate_pct
    FROM customers
    WHERE NumWebVisitsMonth > 5
      AND Total_Spend < (SELECT AVG(Total_Spend) FROM customers)
      AND Response = 0
    GROUP BY Country, Education
    ORDER BY avg_web_visits DESC
    LIMIT 10;
""",

"8. Ideal Target Customer Profile": """
    SELECT
        CASE 
            WHEN Age BETWEEN 18 AND 30 THEN '18-30'
            WHEN Age BETWEEN 31 AND 45 THEN '31-45'
            WHEN Age BETWEEN 46 AND 60 THEN '46-60'
            ELSE '60+'
        END AS Age_Band,
        Education,
        Marital_Status,
        ROUND(AVG(Income), 2)       AS avg_income,
        ROUND(AVG(Total_Spend), 2)  AS avg_spend,
        ROUND(AVG(Response)*100, 2) AS response_rate_pct,
        COUNT(*) AS num_customers
    FROM customers
    GROUP BY Age_Band, Education, Marital_Status
    ORDER BY response_rate_pct DESC
    LIMIT 10;
""",

"9. Window Function — Spend Rank by Country": """
    SELECT Country, ID, Total_Spend, spend_rank
    FROM (
        SELECT
            Country,
            ID,
            Total_Spend,
            RANK() OVER (PARTITION BY Country ORDER BY Total_Spend DESC) AS spend_rank
        FROM customers
    ) ranked
    WHERE spend_rank <= 3;
""",

"10. Campaign Acceptance Rate per Campaign": """
    SELECT
        'Cmp1' AS Campaign, ROUND(AVG(AcceptedCmp1)*100, 2) AS acceptance_pct FROM customers
    UNION ALL
    SELECT 'Cmp2', ROUND(AVG(AcceptedCmp2)*100, 2) FROM customers
    UNION ALL
    SELECT 'Cmp3', ROUND(AVG(AcceptedCmp3)*100, 2) FROM customers
    UNION ALL
    SELECT 'Cmp4', ROUND(AVG(AcceptedCmp4)*100, 2) FROM customers
    UNION ALL
    SELECT 'Cmp5', ROUND(AVG(AcceptedCmp5)*100, 2) FROM customers
    UNION ALL
    SELECT 'Last (Response)', ROUND(AVG(Response)*100, 2) FROM customers
    ORDER BY acceptance_pct DESC;
"""
}

for title, query in queries.items():
    print(f"\n{'='*55}")
    print(f"  {title}")
    print('='*55)
    try:
        result = pd.read_sql_query(query, conn)
        print(result.to_string(index=False))
    except Exception as e:
        print(f"  ⚠️ Error: {e}")

conn.close()
print("\n✅ All SQL queries done!")