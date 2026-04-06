import requests
from bs4 import BeautifulSoup
import pandas as pd
import time


def obtener_html(url):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Error al obtener HTML: {e}")
        return None


def extraer_productos(html):
    soup = BeautifulSoup(html, 'html.parser')
    productos = []

    contenedores = soup.select("div.product.details.product-item-details")

    if not contenedores:
        return None  # No más productos

    for item in contenedores:
        producto = {}

        # Marca
        marca = item.select_one("strong.product.brand.product-item-brand a")
        producto['marca'] = marca.text.strip() if marca else ''

        # Nombre
        nombre = item.select_one("strong.product.name.product-item-name a")
        producto['nombre'] = nombre.text.strip() if nombre else ''

        # Código
        codigo = item.select_one("strong.product.sku.product-item-sku")
        producto['codigo'] = codigo.text.replace("Código", "").strip() if codigo else ''

        # Precio especial (oferta)
        precio_oferta = item.select_one("span.special-price span.price")
        producto['precio_oferta'] = precio_oferta.text.replace("S/", "").strip().replace("\xa0",
                                                                                         "") if precio_oferta else ''

        # Precio regular (normal)
        precio_regular = item.select_one("span.old-price span.price")
        producto['precio_regular'] = precio_regular.text.replace("S/", "").strip().replace("\xa0",
                                                                                           "") if precio_regular else ''

        productos.append(producto)

    return productos


# Iteración por páginas
todos_productos = []
pagina = 1

while True:
    print(f"Procesando página {pagina}...")
    url = f'https://hiraoka.com.pe/celulares/celulares/smartphones?p={pagina}'
    html = obtener_html(url)

    if not html:
        break

    productos = extraer_productos(html)

    if not productos:
        print("No se encontraron más productos. Fin del scraping.")
        break

    todos_productos.extend(productos)
    pagina += 1
    time.sleep(1)  # Espera para evitar bloqueo

# Guardar en Excel
df = pd.DataFrame(todos_productos)
df.to_excel("hiraoka_celulares.xlsx", index=False)
print("Datos exportados a 'hiraoka_celulares.xlsx'")
