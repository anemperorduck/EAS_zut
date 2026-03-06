import pandas as pd
import json

# Read Excel file (replace 'your_file.xlsx' with your actual Excel file name)
excel_file = r'/home/zutnlp203/zqh/baishitong/backend/xueke/xueke.xlsx'  # Update with your file path
df = pd.read_excel(excel_file, header=None)  # No headers

# Create data list using column indices (0 for first column, 1 for second column)
data = [
    {
        "query": row[0],  # First column as query
        "answer": row[1]  # Second column as answer
    }
    for _, row in df.iterrows()
]

# Write to JSON file
with open('exam_urls.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=4)

print("JSON file 'exam_urls.json' has been generated successfully.")