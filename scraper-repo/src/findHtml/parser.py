from bs4 import BeautifulSoup


def parse_page_title(html: str) -> str:
    """Extrae el título de la página a partir del HTML.

    Esto permite testear la lógica de parseo sin arrancar Selenium.
    """
    soup = BeautifulSoup(html, "html.parser")
    if soup.title and soup.title.string:
        return soup.title.string.strip()
    h1 = soup.find("h1")
    return h1.get_text(strip=True) if h1 else ""


def parse_card_holders(html: str) -> list[str]:
    """Extrae el texto de los elementos 'card-holder'."""
    soup = BeautifulSoup(html, "html.parser")
    card_holders = soup.find_all(class_="card-holder")
    return [holder.get_text(strip=True) for holder in card_holders]