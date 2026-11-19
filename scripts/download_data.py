import os
import urllib.request
import pandas as pd

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

# UCI Student Performance dataset URLs
URL_MAT = "https://raw.githubusercontent.com/cfgranda/ps4ds/main/data/student_grades/student-mat.csv"
URL_POR = "https://raw.githubusercontent.com/cfgranda/ps4ds/main/data/student_grades/student-por.csv"

def download_file(url, target_path):
    print(f"Downloading from {url} to {target_path}...")
    headers = {'User-Agent': 'Mozilla/5.0'}
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as response, open(target_path, 'wb') as out_file:
        data = response.read()
        out_file.write(data)
    print(f"Downloaded {len(data)} bytes -> {target_path}")

def main():
    mat_path = os.path.join(RAW_DIR, "student-mat.csv")
    por_path = os.path.join(RAW_DIR, "student-por.csv")

    if not os.path.exists(mat_path):
        download_file(URL_MAT, mat_path)
    else:
        print("student-mat.csv already exists.")

    if not os.path.exists(por_path):
        download_file(URL_POR, por_path)
    else:
        print("student-por.csv already exists.")

    # Validate downloads
    for path, name in [(mat_path, "Mathematics"), (por_path, "Portuguese")]:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                first_line = f.readline()
                sep = ';' if ';' in first_line else ','
            df = pd.read_csv(path, sep=sep)
            print(f"[OK] {name} dataset: shape = {df.shape}")
            print(f"     Columns ({len(df.columns)}): {list(df.columns[:8])}...")
        else:
            print(f"[ERROR] Failed to find {path}")

if __name__ == "__main__":
    main()
