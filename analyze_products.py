import pandas as pd

# Read the CSV file
df = pd.read_csv('products_unique.csv')

print(f"Total unique products scraped: {len(df)}")
print("\nProducts by category:")
print(df['category'].value_counts())

print("\nSample products from different categories:")
for cat in df['category'].unique()[:5]:
    print(f"\n{cat}:")
    sample_products = df[df['category']==cat]['product_name'].head(3).tolist()
    for product in sample_products:
        print(f"  - {product}")