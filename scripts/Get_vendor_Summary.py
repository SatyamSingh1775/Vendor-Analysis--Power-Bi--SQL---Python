import sqlite3
import pandas as pd
import logging
from ingestion_db import ingest_db

# Setup logging
logging.basicConfig(
    filename="logs/get_vendor_summary.log",
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filemode="a"
)

# Function to create vendor sales summary
def create_vendor_summary(conn):
    vendor_sales_summary = pd.read_sql_query("""
    WITH FreightSummary AS (
        SELECT 
            VendorName,
            SUM(Freight) AS FreightCost
        FROM vendor_invoice
        GROUP BY VendorName
    ),
    PurchaseSummary AS (
        SELECT 
            P.VendorNumber,
            P.VendorName,
            P.Brand,
            P.Description,
            P.PurchasePrice,
            PP.Price AS ActualPrice,
            PP.Volume,
            SUM(P.Quantity) AS TotalPurchaseQuantity,
            SUM(P.Dollars) AS TotalPurchaseDollars
        FROM purchases P
        JOIN purchase_prices PP
            ON P.Brand = PP.Brand 
        WHERE P.PurchasePrice > 0 
        GROUP BY 
            P.VendorNumber,
            P.VendorName,
            P.Brand,
            P.Description,
            P.PurchasePrice,
            PP.Price,
            PP.Volume
    ),
    SalesSummary AS (
        SELECT 
            VendorNo,
            Brand,
            SUM(SalesQuantity) AS TotalSalesQuantity,
            SUM(SalesDollars) AS TotalSalesDollars,
            SUM(SalesPrice) AS TotalSalesPrice,
            SUM(ExciseTax) AS TotalExciseTax
        FROM sales
        GROUP BY VendorNo, Brand
    )
    
    SELECT 
        ps.VendorNumber,
        ps.VendorName,
        ps.Brand,
        ps.Description,
        ps.PurchasePrice,
        ps.ActualPrice,
        ps.Volume,
        ps.TotalPurchaseQuantity,
        ps.TotalPurchaseDollars,
        ss.TotalSalesQuantity,
        ss.TotalSalesDollars,
        ss.TotalSalesPrice,
        ss.TotalExciseTax,
        fs.FreightCost
    FROM PurchaseSummary ps
    LEFT JOIN SalesSummary ss
        ON ps.VendorNumber = ss.VendorNo AND ps.Brand = ss.Brand
    LEFT JOIN FreightSummary fs
        ON ps.VendorName = fs.VendorName
    ORDER BY ps.TotalPurchaseDollars DESC
    """, conn)
    return vendor_sales_summary  # FIXED INDENT


# Function to clean and engineer new columns
def clean_data(df):
    df['Volume'] = df['Volume'].astype('float64')
    df.fillna(0, inplace=True)
    df['VendorName'] = df['VendorName'].str.strip()
    df['GrossProfit'] = df['TotalSalesDollars'] - df['TotalPurchaseDollars']
    df['ProfitMargin'] = (df['GrossProfit'] / df['TotalSalesDollars']) * 100
    df['StockTurnOver'] = df['TotalSalesQuantity'] / df['TotalPurchaseQuantity']
    df['SalesToPurchaseRatio'] = df['TotalSalesDollars'] / df['TotalPurchaseDollars']
    return df

# Main script
if __name__ == '__main__':
    conn = sqlite3.connect('intevtory.db')

    logging.info("Creating Vendor Summary Table...")
    summary_df = create_vendor_summary(conn)
    logging.info(summary_df.head())

    logging.info("Cleaning Data...")
    clean_df = clean_data(summary_df)
    logging.info(clean_df.head())

    logging.info("Ingesting Data to DB...")
    ingest_db(clean_df, 'vendor_sales_summary', conn)
    logging.info("Completed Successfully!")


