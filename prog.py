# GRUPO: P16G

# Desenvolvam o trabalho neste ficheiro.
# Podem criar outros ficheiros e importá-los aqui.

from pathlib import Path
from pathlib import Path
import webview

BASEDIR = Path(__file__).parent
database = BASEDIR / "produtos.txt"
html_file = BASEDIR / "index.html"

# Ler a base de dados
def read_database(database_file):
    product_dict = {}
    with open(database_file, "r") as database:
        try:
            next(database)
            for product_info in database:
                product_info = product_info.strip()
                code, name, category, price, stock, receipt = product_info.split(";")
                product_dict[code] = {
                    "name": name,
                    "category": category,
                    "price": float(price),
                    "stock": int(stock),
                    "receipt": receipt == "S",
                }
        except ValueError as e:
            print("Ocorreu um erro ao ler a base de dados:", e)
            return None
    return product_dict

class Api:
    #Consultar produtos disponíveis
    def get_products(self):
        products = read_database(database)
        if products is None:
            products = {}
        result = []
        for code, info in products.items():
            # para ficar mais fácil para o javascript ler na interface
            item = {
                "code": code,
                "name": info["name"],
                "category": info["category"],
                "price": info["price"],
                "stock": info["stock"],
                "receipt": info["receipt"],
            }
            result.append(item)
        return result

    #Adicionar produtos ao carrinho


    #Consultar o carrinho de compras


    #Aplicar comparticipações por categoria


    #Pagar e emitir fatura


    #Terminar e guardar o stock



def main():
    product_list = read_database(database)
    print(product_list)

    webview.create_window(
        title="FPharmacy",
        url=str(html_file),
        js_api=Api(),
        width=1060,
        height=740,
    )
    webview.start()


if __name__ == "__main__":
    main()

