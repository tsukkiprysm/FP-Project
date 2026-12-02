# GRUPO: P16G

# Desenvolvam o trabalho neste ficheiro.
# Podem criar outros ficheiros e importá-los aqui.

from pathlib import Path
from html import escape
import webview

# caminhos e ficheiros
BASEDIR = Path(__file__).parent
database = BASEDIR / "produtos.txt"
arquivo_comparticipacoes = BASEDIR / "comparticipacoes.txt"
html_file = BASEDIR / "index.html"

# estado do programa - variáveis globais
products = {}            # código -> dicionário com os dados do produto
comparticipacoes = {}    # categoria (minúsculas) -> percentagem
cart = {}                # código -> quantidade
window = None            # janela do pywebview

# Ler a base de dados
def read_database(file):
    product_dict = {}
    with open(file, "r") as database:
        try:
            next(database) #pula a primeira linha
            for product_info in database:
                product_info = product_info.strip()
                if product_info == "": continue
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

# Ler comparticipacoes
def read_comparticipacoes(file):
    compart_dict = {}
    with open(file, "r") as compartlist:
        try:
            next(compartlist) #pula a primeira linha
            for compart_info in compartlist:
                compart_info = compart_info.strip()
                if compart_info == "": continue
                category, percentage = compart_info.split(";")
                compart_dict[category] = {
                    "percentage": percentage
                }
        except ValueError as e:
            print("Ocorreu um erro ao ler as comparticipações:", e)
            return None
    return compart_dict

# Devolve o elemento do DOM
def get(selector):
    return window.dom.get_element(selector)

# Substitui o conteúdo do elemento por HTML e agora permite adicionar mais do que 1 elemento
def fill(selector, pieces):
    element = get(selector)
    element.empty()
    for piece in pieces:
        element.append(piece)

# Consultar produtos disponíveis
# Render dos cards de produtos
def render_catalog(items):
    #items é uma lista de (código, produto_info)

    # se não houver nada lá, obviamente não dá render.
    if len(items) == 0:
        fill("#grelha", ["<p>Nenhum produto encontrado.</p>"])
        return

    cards = []
    for code, p in items:
        if p["stock"] > 0:
            stock_text = f"Stock: {p['stock']}"
        else:
            stock_text = "Esgotado"

        price = f"{p['price']:.2f}€".replace(".", ",")

        cards.append(f"""
        <div class="card">
          <div class="nome">{escape(p['name'])}</div>
          <div class="preco">{price}</div>
          <div class="stock">{stock_text}</div>
          <div class="controles">
            <button id="remove-{code}" class="btn-circ">−</button>
            <span>0</span>
            <button id="add-{code}" class="btn-circ">+</button>
          </div>
        </div>""")

    fill("#grelha", cards)

    # os botões só existem depois de o HTML estar na página
    # (o "c=code" garante que cada botão fica com o seu próprio código)
    #for code, p in items:
        #get(f"#add-{code}").events.click += lambda e, c=code: add_to_cart(c)
        #get(f"#remove-{code}").events.click += lambda e, c=code: remove_from_cart(c)

# Adicionar produtos ao carrinho
#def add_product_to_cart():


# Consultar o carrinho de compras


# Aplicar comparticipações por categoria


# Pagar e emitir fatura


#Terminar e guardar o stock


# Carregar funções após o html carregar
def on_loaded():
    render_catalog(list(products.items()))


def main():
    global products, comparticipacoes, window

    products = read_database(database) or {}
    comparticipacoes = read_comparticipacoes(arquivo_comparticipacoes) or {}

    window = webview.create_window(
        title="FPharmacy",
        url=str(html_file),
        width=1060,
        height=740,
    )
    window.events.loaded += on_loaded
    webview.start(debug=True)

if __name__ == "__main__":
    main()

