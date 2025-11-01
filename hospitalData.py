import pandas as pd
import numpy as np



#  خواندن داده‌ها

df=pd.read_csv("hospital.csv")


#  تبدیل مقادیر عددی و حذف نویزهای پایه

print(df.columns)
numeric_cols = ['daily_patients', 'treated_patients', 'discharged_patients', 'deaths']
find_nan=df[numeric_cols].isna().sum()

# تبدیل داده‌های غیرعددی به NaN

for col in numeric_cols:
    df[col]=pd.to_numeric(df[col], errors='coerce')
    

#  پر کردن مقادیر خالی با میانه

for col in numeric_cols:
    df[col] = df[col].fillna(df[col].median())



# تصحیح تناقض‌ها بین مجموع بیماران و تعداد روزانه
mask_mismatch = (df['treated_patients'] + df['discharged_patients'] + df['deaths']) > df['daily_patients']
df.loc[mask_mismatch, 'daily_patients'] = (
    df['treated_patients'] + df['discharged_patients'] + df['deaths']
)

print(mask_mismatch.sum())  


#  روش Binning (میانگین سبد) برای کاهش نویز داده‌های عددی  

def mean_binning(series, n_bins=5):
    """
    تقسیم داده‌ها به n_bins سبد مساوی و جایگزینی مقادیر
    هر سبد با میانگین آن سبد.
    """
    sorted_series = series.sort_values().reset_index(drop=True)
    bins = np.array_split(sorted_series, n_bins)
    smoothed_values = []

    for b in bins:
        mean_val = b.mean()
        smoothed_values.extend([mean_val] * len(b))

# بازگرداندن به ترتیب اصلی
    smoothed_series = pd.Series(smoothed_values, index=sorted_series.index)
    smoothed_series = smoothed_series.reindex(series.sort_values().index)
    smoothed_series = smoothed_series.reindex_like(series)
    return smoothed_series


# اعمال روش میانگین سبد برای هر ستون عددی
for col in numeric_cols:
    df[col] = mean_binning(df[col], n_bins=5)

print(" تکنیک میانگین سبد (Mean Binning) اعمال شد.\n")


#  حذف رکوردهای تکراری و ذخیره خروجی

df_cleaned = df.drop_duplicates().reset_index(drop=True)
df_cleaned.to_csv("hospital_cleaned.csv", index=False)



report = {
    "step": [
        "Missing Value Imputation (Median)",
        "Sum Correction",
        "Mean Binning (Noise Reduction)"
    ],
    "description": [
        "Replacing missing values with group median",
        "Correcting cases where the sum of treated + discharged + deceased exceeded total patients",
        "Smoothing numerical data using mean binning method"
    ]
}


report_df = pd.DataFrame(report)
report_df.to_csv("hospital_cleaning_report.csv", index=False)

print(" داده‌ها پاکسازی و ذخیره شدند:")
print("  • hospital_cleaned.csv")
print("  • hospital_cleaning_report.csv")
