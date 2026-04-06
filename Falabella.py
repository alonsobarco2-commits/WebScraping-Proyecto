import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

def obtener_html(url):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        respuesta = requests.get(url, headers=headers, timeout=10)

        if respuesta.status_code == 200:
            return respuesta.text
        else:
            print(f' Error al acceder a la página: {url}')
            return None

    except Exception as e:
        print(f' Error al obtener la página: {e}')
        return None

def extraer_info_producto(html):
    soup = BeautifulSoup(html, 'html.parser')
    productos = []

    pods = soup.select("div.pod-summary")

    if not pods:
        return None  # Fin de productos

    for pod in pods:
        producto = {}

        # Buscar hermano pod-details
        pod_details = pod.find_previous_sibling("div", class_="pod-details")

        if pod_details:
            marca_tag = pod_details.select_one("b.pod-title")
            subtitulo_tag = pod_details.select_one("b.pod-subTitle")
            vendedor_tag = pod_details.select_one("b.pod-sellerText")

            marca = marca_tag.text.strip() if marca_tag else ''
            subtitulo = subtitulo_tag.text.strip() if subtitulo_tag else ''
            producto['nombre'] = f"{marca} {subtitulo}".strip()
            producto['vendedor'] = vendedor_tag.text.strip() if vendedor_tag else ''
        else:
            producto['nombre'] = ''
            producto['vendedor'] = ''

        # Precios
        cmr = pod.select_one("li[data-cmr-price]")
        producto['precio_cmr'] = cmr['data-cmr-price'].strip() if cmr and cmr.has_attr('data-cmr-price') else ''

        internet = pod.select_one("li[data-internet-price]")
        producto['precio_internet'] = internet['data-internet-price'].strip() if internet and internet.has_attr('data-internet-price') else ''

        normal = pod.select_one("li[data-normal-price]")
        producto['precio_normal'] = normal['data-normal-price'].strip() if normal and normal.has_attr('data-normal-price') else ''

        # Descuento
        descuento = pod.select_one("span.discount-badge-item")
        producto['descuento'] = descuento.text.strip() if descuento else ''

        # Beneficios
        badges = pod.select("span.pod-badges-item")
        producto['beneficios'] = ", ".join([badge.text.strip() for badge in badges if badge.text.strip()])

        # Calificación
        rating = pod.select_one("div.ratings")
        producto['calificacion'] = rating['data-rating'] if rating and rating.has_attr('data-rating') else ''

        # Reseñas
        reseñas = pod.select_one("span.reviewCount")
        producto['reseñas'] = reseñas.text.strip("()") if reseñas else ''

        productos.append(producto)

    return productos

# SCRAPING MULTIPÁGINA
base_url = "https://www.falabella.com.pe/falabella-pe/category/cat760706/Celulares-y-Telefonos?page=1"
todos_los_productos = []
pagina = 1

print(" Iniciando scraping por páginas...")

while True:
    url = base_url + str(pagina)
    print(f" Procesando página {pagina}...")
    html = obtener_html(url)

    if not html:
        print(" Error al obtener HTML. Deteniendo.")
        break

    productos = extraer_info_producto(html)

    if not productos:
        print(" No se encontraron más productos. Fin del scraping.")
        break

    todos_los_productos.extend(productos)
    pagina += 1

    time.sleep(2)  # Espera para no sobrecargar el servidor

# Exportar a Excel
if todos_los_productos:
    df = pd.DataFrame(todos_los_productos)
    df.to_excel('productos_falabella.xlsx', index=False)
    print(f" Exportado exitosamente {len(df)} productos a 'productos_falabella.xlsx'")
else:
    print(" No se encontraron productos para exportar.")
