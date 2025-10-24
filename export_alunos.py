import csv
from firebird.driver import connect, driver_config
import subprocess
import sys

def install(package):
    subprocess.check_call([sys.executable, "-m", "pip", "install", package])

try:
    import pandas as pd
except ImportError:
    print("Pandas not found. Installing...")
    install('pandas')
    import pandas as pd

try:
    import numpy as np
except ImportError:
    print("Numpy not found. Installing...")
    install('numpy')
    import numpy as np

# Specify the path to the Firebird client library
driver_config.fb_client_library.value = r'C:\Program Files (x86)\Firebird\Firebird_5_0\fbclient.dll'

DB_PATH = 'c:\\Users\\inove\\Desktop\\eleandro\\backup\\Backup Alto Uruguai\\projanalise\\4724_AD_2025_10_08_08_23_20.FDB'
USER = 'sysdba'
PASSWORD = 'masterkey'
CSV_FILE = 'c:\\Users\\inove\\Desktop\\eleandro\\backup\\Backup Alto Uruguai\\projanalise\\alunos.csv'

try:
    con = connect(database=DB_PATH, user=USER, password=PASSWORD)
    cur = con.cursor()

    cur.execute("""    SELECT
        A.*,
        C.CID_NOME AS NOME_CIDADE,
        (SELECT LIST(T.TEL_NRDDD || '-' || T.TEL_NUMERO) FROM TELEFONE T WHERE T.IDF_PESSOA = P.ID_PESSOA) AS TELEFONES
    FROM
        ALUNO A
    LEFT JOIN CIDADE C ON A.IDF_NATURALIDADE = C.ID_CIDADE
    LEFT JOIN PESSOA P ON A.IDF_PESSOA = P.ID_PESSOA
""")
    rows = cur.fetchall()
    
    # Get column names from cursor description
    column_names = [desc[0] for desc in cur.description]

    # Create a pandas DataFrame
    df = pd.DataFrame(rows, columns=column_names)

    # --- Data Processing ---

    # 1. Filter by date
    df['ALU_DTCAD'] = pd.to_datetime(df['ALU_DTCAD'])
    df = df[df['ALU_DTCAD'] > '2024-06-30']

    # 2. Map ALU_NACIO
    df['ALU_NACIO'] = df['ALU_NACIO'].replace(0, 'brasileiro')

    # 3. Pad ALU_CPF
    df['ALU_CPF'] = df['ALU_CPF'].astype(str).str.zfill(11)

    # 4. Fix ALU_SEXO
    df['ALU_SEXO'] = df['ALU_SEXO'].replace(-1, np.nan)
    df['ALU_SEXO'] = df['ALU_SEXO'].replace({0: 'Feminino', 1: 'Masculino'})

    # 5. Remove empty columns
    cols_to_drop = df.columns[df.isnull().all()]
    cols_to_drop = [col for col in cols_to_drop if col != 'IDF_NATURALIDADE']
    df.drop(columns=cols_to_drop, inplace=True)

    # --- End of Data Processing ---

    # Convert DataFrame back to list of lists
    processed_rows = df.values.tolist()
    
    # Get the final column names after dropping empty columns
    final_column_names = df.columns.tolist()

    with open(CSV_FILE, 'w', newline='', encoding='utf-8') as csvfile:
        csv_writer = csv.writer(csvfile)
        
        # Write header
        csv_writer.writerow(final_column_names)
        
        # Write data rows
        csv_writer.writerows(processed_rows)

    print(f"Data from 'alunos' table has been processed and exported to {CSV_FILE}")

except Exception as e:
    print(f"An error occurred: {e}")

finally:
    if 'cur' in locals() and cur:
        cur.close()
    if 'con' in locals() and con:
        con.close()