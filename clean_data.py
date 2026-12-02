import pandas as pd

df = pd.read_csv("data/sales.csv", encoding="latin-1")

# 1) توحيد أسماء الأعمدة
df.columns = df.columns.str.strip().str.replace(" ", "_").str.replace("-", "_")

# 2) شيل الصفوف المكررة
before = len(df)
df = df.drop_duplicates()
print(f"اتشال {before - len(df)} صف مكرر")

# 3) تحويل التواريخ
for col in df.columns:
    if "date" in col.lower():
        df[col] = pd.to_datetime(df[col], errors="coerce")

# 4) تنضيف النصوص من المسافات الزيادة
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].str.strip()

# 5) شيل الصفوف اللي ناقصها بيانات أساسية
key_cols = [c for c in ["Order_Date", "Sales", "Profit"] if c in df.columns]
before = len(df)
df = df.dropna(subset=key_cols)
print(f"اتشال {before - len(df)} صف ناقص")

# 6) شيل القيم الغلط
if "Sales" in df.columns:
    df = df[df["Sales"] > 0]
if "Quantity" in df.columns:
    df = df[df["Quantity"] > 0]
if "Discount" in df.columns:
    df = df[df["Discount"].between(0, 1)]

# 7) أعمدة جاهزة للـ Dashboard
if "Order_Date" in df.columns:
    df["Year"] = df["Order_Date"].dt.year
    df["Month"] = df["Order_Date"].dt.month
    df["YearMonth"] = df["Order_Date"].dt.to_period("M").astype(str)
if {"Profit", "Sales"} <= set(df.columns):
    df["Margin_Pct"] = df["Profit"] / df["Sales"] * 100

# 8) احفظ النسخة النضيفة
df.to_csv("data/sales_clean.csv", index=False)
print("\nالحجم النهائي:", df.shape)
print("اتحفظ في data/sales_clean.csv")