from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import pandas as pd
import time

# Función para obtener el HTML con navegador ya iniciado
def obtener_html(driver, url):
    driver.get(url)
    time.sleep(2.5)  # espera para que se cargue el contenido dinámico
    return driver.page_source

# Función para extraer los datos del HTML
def extraer_productos(html):
    soup = BeautifulSoup(html, 'html.parser')
    productos = []

    showcase_items = soup.select("div.Showcase__details")
    if not showcase_items:
        return []

    for item in showcase_items:
        producto = {}

        marca = item.select_one("div.Showcase__brand a")
        producto['marca'] = marca.text.strip() if marca else ""

        nombre = item.select_one("button.Showcase__name")
        producto['nombre'] = nombre.text.strip() if nombre else ""

        vendedor = item.select_one("span.Showcase__SellerName")
        producto['vendedor'] = vendedor.text.strip() if vendedor else ""

        old_price = item.select_one("div.Showcase__oldPrice span.price")
        producto['precio_original'] = old_price.text.replace("S/", "").strip() if old_price else ""

        sale_price = item.select_one("div.Showcase__salePrice span.price")
        producto['precio_oferta'] = sale_price.text.replace("S/", "").strip() if sale_price else ""

        oh_price = item.select_one("div.Showcase__ohPrice span.price")
        producto['precio_oh'] = oh_price.text.replace("S/", "").strip() if oh_price else ""

        productos.append(producto)

    return productos

# ---------- Configurar y abrir navegador una sola vez ----------
options = Options()
options.headless = True  # Cambia a False si deseas ver el navegador
options.add_argument("--window-size=1920,1080")
options.add_argument("--disable-gpu")
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

# ---------- Scraping de múltiples páginas ----------
base_url = "https://www.plazavea.com.pe/tecnologia/telefonia/celulares-y-smartphones?page="
todos_los_productos = []
pagina = 1
pagina_max = 104

print(" Iniciando scraping (navegador persistente)...")

while pagina <= pagina_max:
    url = base_url + str(pagina)
    print(f" Procesando página {pagina}...")
    html = obtener_html(driver, url)
    productos = extraer_productos(html)

    if not productos:
        print("No se encontraron productos. Fin del scraping.")
        break

    todos_los_productos.extend(productos)
    print(f"Productos encontrados en esta página: {len(productos)}")
    pagina += 1
    time.sleep(1.5)

# Cerrar el navegador después de terminar
driver.quit()

# Guardar a Excel
if todos_los_productos:
    df = pd.DataFrame(todos_los_productos)
    df.to_excel("productos_plazavea_selenium.xlsx", index=False)
    print(f"\n Se guardaron {len(df)} productos en 'productos_plazavea_selenium.xlsx'")
else:
    print("️ No se encontró ningún producto.")
