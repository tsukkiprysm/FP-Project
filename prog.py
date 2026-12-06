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

# estado do programa (variáveis globais)
products = {}            # código -> dicionário com os dados do produto
comparticipacoes = {}    # categoria (minúsculas) -> percentagem
cart = {}                # código -> quantidade
window = None            # janela do pywebview
selected = set()         # filtros marcados

# Ler a base de dados
def read_database(file):
    product_dict = {}
    with open(file, "r") as database:
        try:    
            next(database) #pula a primeira linha
            for product_info in database:
                product_info = product_info.strip()
                if product_info == "": continue
                code, name, category, price, stock, compart = product_info.split(";")
                product_dict[code] = {
                    "name": name,
                    "category": category,
                    "price": float(price),
                    "stock": int(stock),
                    "compart": compart == "S",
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

        cart_quantity = cart.get(code, 0)

        cards.append(f"""
        <div class="card">
          <div class="nome">{escape(p['name'])}</div>
          <div class="preco">{price}</div>
          <div class="stock">{stock_text}</div>
          <div class="controles">
            <button id="remove-{code}" class="btn-circ" {"disabled" if cart_quantity == 0 else ""}>−</button>
            <span id="qty-{code}">{cart_quantity}</span>
            <button id="add-{code}" class="btn-circ" {"disabled" if p['stock'] <= 0 or cart_quantity >= p['stock'] else ""}>+</button>
          </div>
        </div>""")

    fill("#grelha", cards)

    # comentado pq as funções n existem ainda
    # o "c=code" garante que cada botão fica com o seu próprio código
    for code, p in items:
        get(f"#add-{code}").events.click += lambda e, c=code: add_to_cart(c)
        get(f"#remove-{code}").events.click += lambda e, c=code: remove_from_cart(c)

# Render das categorias:
def fill_categories():
    categories = set()
    for p in products.values():    #pega os valores dos produtos
        categories.add(p["category"])     #adiciona a categoria, o set previne que elas repitam
    sorted_categories = sorted(categories)      #sorted por questão de melhor leitura

    options = []
    for number, category in enumerate(sorted_categories):
        options.append(f'<label class="filtro-item"><input type="checkbox" id="chk-{number}">{escape(category)}</label>')
    fill("#categorias", options)

    for number, category in enumerate(sorted_categories):
        get(f"#chk-{number}").events.click += lambda e, c=category: toggle_filter(c)

# Selecionar produtos por categoria
def toggle_filter(name):

    # marca/desmarca o filtro
    if name in selected:
        selected.remove(name)
    else:
        selected.add(name)

    categories = selected - {"comparticipado"}   # só as categorias marcadas

    # escolher os produtos que cumprem os filtros
    items = []
    for code, p in products.items():
        if len(categories) > 0 and p["category"] not in categories:
            continue
        if "comparticipado" in selected and not p["compart"]:
            continue
        items.append((code, p))

    render_catalog(items)

# Adicionar produtos ao carrinho    
def add_to_cart(code):
    if code not in products:
        return

    product = products[code]

    if product["stock"] <= 0:
        return

    if code in cart:
        if cart[code] < product["stock"]:
            cart[code] += 1
    else:
        cart[code] = 1
    
    print(cart)
    update_cart_display(code)

# Remover produto do carrinho
def remove_from_cart(code):
    if code not in cart:
        return
    
    cart[code] -= 1
    
    if cart[code] <= 0:
        cart.pop(code, None)
        print(cart)

    print(cart)
    update_cart_display(code)

#Atualiza o span do numero de produtos no carrinho
def update_cart_button():

    total = sum(cart.values())
    span_element = get("#total-qtd")
    if span_element:
        span_element.text = str(total)

# Atualiza o span de quantidade
def update_cart_display(code):
    # Encontrar o elemento span que mostra a quantidade
    span_element = get(f"#qty-{code}")
    if span_element:
        quantidade = cart.get(code, 0)
        span_element.text = str(quantidade)
        
        # Atualizar estado dos botões
        btn_add = get(f"#add-{code}")
        btn_remove = get(f"#remove-{code}")
        
        if btn_add and btn_remove:
            # Desabilitar botão - se quantidade for 0
            if quantidade == 0:
                btn_remove.attributes["disabled"] = 'disabled'
            else:
                btn_remove.attributes["disabled"] = None
            
            # Desabilitar botão + se atingiu stock máximo
            produto = products.get(code)
            if produto and quantidade >= produto["stock"]:
                btn_add.attributes["disabled"] = 'disabled'
            else:
                btn_add.attributes["disabled"] = None
    update_cart_button()

# Consultar o carrinho de compras
# Aplicar comparticipações por categoria
def show_page(page):
    print('Ele carrega a página')
    if page == "catalogo":
        get("#pagina-carrinho").hide()
        get("#pagina-catalogo").show()
        get("#pagina-fatura").hide()
        render_catalog(list(products.items()))

    elif page == "carrinho":
        get("#pagina-catalogo").hide()
        get("#pagina-carrinho").show()
        get("#pagina-fatura").hide()
        render_carrinho()
    elif page == "fatura":
        get("#pagina-catalogo").hide()
        get("#pagina-carrinho").hide()
        get("#pagina-fatura").show()
        emitir_fatura()
    elif page == "finalizar":
        get("#pagina-carrinho").hide()
        get("#pagina-fatura").hide()
        get("#pagina-catalogo").show()

        update_stock()   # desconta o stock, grava no ficheiro e limpa o carrinho

        # limpar os filtros: esvazia o set e desmarca todas as checkboxes no HTML
        selected.clear()
        window.evaluate_js("document.querySelectorAll('input[type=checkbox]').forEach(c => c.checked = false)")

        # desenhar o catálogo de novo, com todos os produtos e o stock atualizado
        render_catalog(list(products.items()))

def render_carrinho():

    carrinho = []

    for code,quant in cart.items():
        nome = products[code]['name']
        if products[code]['compart'] == True:
            price = round(quant*(products[code]['price'] - (products[code]['price']*(1/float(comparticipacoes[products[code]['category']]['percentage'])))),2)
        else:
            price = quant*products[code]['price']

        carrinho.append(
            f"""
        <div class="card">
          <div class="nome">{escape(products[code]['name'])}</div>
          <div class="preco">{round(price,2)}€</div>
          <div class="stock">{quant}</div>
        </div>""")

    fill("#conteudo-carrinho", carrinho)

# Pagar e emitir fatura

def calcular_linha(code, quant):
    produto = products[code]
    bruto = quant * produto["price"]
    desconto = 0

    if produto["compart"]:
        # procura a categoria tal como está, ou em minúsculas
        info = comparticipacoes.get(produto["category"]) or comparticipacoes.get(produto["category"].lower())
        if info:
            desconto = bruto * float(info["percentage"]) / 100

    return bruto, desconto, bruto - desconto

def emitir_fatura():
    # carrinho vazio: não há nada para faturar
    if len(cart) == 0:
        return

    # agrupar os códigos por categoria: {"analgésicos": ["P001", "P003"], ...}
    categories = {}
    for code in cart:
        category = products[code]["category"]
        if category not in categories:
            categories[category] = []
        categories[category].append(code)

    # totais da fatura inteira
    total_bruto = 0
    total_desconto = 0
    total_pagar = 0

    linhas = []
    for cat in sorted(categories):
        # linha de cabeçalho da categoria (colspan junta as 5 colunas numa só)
        linhas.append(f'<tr><th colspan="5" style="text-align:left">{escape(cat)}</th></tr>')

        for prod in categories[cat]:
            quant = cart[prod]
            bruto, desconto, total = calcular_linha(prod, quant)

            # somar aos totais gerais
            total_bruto += bruto
            total_desconto += desconto
            total_pagar += total

            if desconto>0:
                comp = f"- {desconto:.2f}€"
            else:
                comp = "-"

            linhas.append(f"""
                <tr>
                    <td>{escape(products[prod]['name'])}</td>
                    <td>{quant}</td>
                    <td>{products[prod]['price']:.2f}€</td>
                    <td>{comp}</td>
                    <td>{total:.2f}€</td>
                </tr>""")

    linhas.append(f"""
            <tr>
                <td colspan="2"><strong>TOTAIS</strong></td>
                <td><strong>{total_bruto:.2f}€</strong></td>
                <td><strong>- {total_desconto:.2f}€</strong></td>
                <td><strong>{total_pagar:.2f}€</strong></td>
            </tr>""")

    # tabela completa: cabeçalho + linhas + totais
    tabela = f"""
        <table style="width:100%">
            <tr>
                <th>Produto</th><th>Qtd</th><th>Preço un.</th><th>Comparticipação</th><th>Total</th>
            </tr>
            {''.join(linhas)}
        </table>"""

    fill("#conteudo-fatura", [tabela])

#Terminar e guardar o stock
# Atualiza o stock no produtos.txt e limpa o carrinho
def update_stock():
    # desconta no stock de cada produto a quantidade que estava no carrinho
    for code, quant in cart.items():
        products[code]["stock"] -= quant

    # lê o ficheiro para guardar a primeira linha (cabeçalho) tal como está
    with open(database, "r") as file:
        header = file.readline()

    # reescreve o ficheiro com o cabeçalho + os produtos atualizados
    with open(database, "w") as file:
        file.write(header)
        for code, p in products.items():
            compart = "S" if p["compart"] else "N"
            file.write(f"{code};{p['name']};{p['category']};{p['price']};{p['stock']};{compart}\n")

    # limpa o carrinho
    cart.clear()
    update_cart_button()   # volta a pôr o número do botão a 0

# Carregar funções após o html carregar
def on_loaded():
    fill_categories()
    get("#chk-compart").events.click += lambda e: toggle_filter("comparticipado")
    print('Ele chega aqui')
    get("#btn-produtos").events.click += lambda e: show_page("catalogo")
    get("#btn-carrinho").events.click += lambda e: show_page("carrinho")
    get("#btn-pagar").events.click += lambda e: show_page("fatura")
    get("#btn-finalizar").events.click += lambda e: show_page("finalizar")
    get("#btn-sair").events.click += lambda e: window.destroy()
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