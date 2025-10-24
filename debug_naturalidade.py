import pandas as pd
from firebird.driver import connect, driver_config

# Specify the path to the Firebird client library
driver_config.fb_client_library.value = r'C:\Program Files (x86)\Firebird\Firebird_5_0\fbclient.dll'

DB_PATH = 'c:\\Users\\inove\\Desktop\\eleandro\\backup\\Backup Alto Uruguai\\projanalise\\4724_AD_2025_10_08_08_23_20.FDB'
USER = 'sysdba'
PASSWORD = 'masterkey'

try:
    con = connect(database=DB_PATH, user=USER, password=PASSWORD)
    cur = con.cursor()

    cur.execute("""
    SELECT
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
    
    print("Primeiras 5 linhas do resultado da consulta:")
    print(df.head())
    
    print("\nColuna NOME_CIDADE:")
    print(df['NOME_CIDADE'].head())


except Exception as e:
    print(f"An error occurred: {e}")

finally:
    if 'cur' in locals() and cur:
        cur.close()
    if 'con' in locals() and con:
        con.close()
