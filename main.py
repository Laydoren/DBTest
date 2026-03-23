import sqlite3
import pandas as pd

connection = sqlite3.connect("baza.db")
cursor = connection.cursor()

#Shop
df_shop = pd.read_excel("data.xlsx", sheet_name="Магазин")
df_shop = df_shop.rename(columns={
    "ID магазина": "id_shop",
    "Район":       "district",
    "Адрес":       "adress",
})
df_shop.to_sql("shop", connection, if_exists="replace", index=False)

#Good
df_good = pd.read_excel("data.xlsx", sheet_name="Товар")
df_good = df_good.rename(columns={
    "Артикул":               "article",
    "Отдел":                 "department",
    "Наименование товара":   "type",
    "Ед_изм":                "unit_of_m",
    "Количество в упаковке": "quantity_in_pack",
    "Цена за упаковку":      "price_per_quan",
})
df_good.to_sql("good", connection, if_exists="replace", index=False)

#Good transtion
df_tr = pd.read_excel("data.xlsx", sheet_name="Движение товаров")
df_tr = df_tr.rename(columns={
    "ID операции":            "id_operation",
    "Дата":                   "date",
    "ID магазина":            "id_shop",
    "Артикул":                "article",
    "Количество упаковок, шт.": "quantity_of_pack",
    "Тип операции":           "operation_type",
})

df_tr["date"] = pd.to_datetime(df_tr["date"]).dt.strftime("%Y-%m-%d")

df_tr.to_sql("good_trasition", connection, if_exists="replace", index=False)

cursor.execute("""
    SELECT
        SUM(gt.quantity_of_pack * g.quantity_in_pack) / 1000.0 AS total_kg
    FROM good_trasition gt
    JOIN good g ON gt.article = g.article
    JOIN shop s ON gt.id_shop = s.id_shop
    WHERE
        g.type LIKE "%Зефир%"
        AND s.adress LIKE "%Металлург%"
        AND gt.date BETWEEN "2023-06-04" AND "2023-06-13"
        AND gt.operation_type = "Поступление"
""")

result = cursor.fetchone()[0]
print(f"Общая масса зефира: {result} кг")

connection.close()