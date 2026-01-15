import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin


def fetch_html(url, timeout=10):
    """
    Fetch raw HTML from a URL.
    """
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    return response.text


def extract_forms(url):
    """
    Extract all forms from a given URL.

    Returns a list of dictionaries:
    {
        action: str,
        method: 'get' or 'post',
        inputs: {name: value}
    }
    """
    html = fetch_html(url)
    soup = BeautifulSoup(html, "html.parser")

    forms = []
    for form in soup.find_all("form"):
        form_details = {}

        # Resolve action URL
        action = form.get("action")
        form_details["action"] = urljoin(url, action) if action else url

        # Method (GET/POST)
        method = form.get("method", "get").lower()
        form_details["method"] = method

        # Extract inputs
        inputs = {}
        for input_tag in form.find_all("input"):
            name = input_tag.get("name")
            if not name:
                continue

            value = input_tag.get("value", "")
            inputs[name] = value

        form_details["inputs"] = inputs
        forms.append(form_details)

    return forms


def print_forms(url):
    """
    Pretty-print discovered forms (for debugging / demo).
    """
    forms = extract_forms(url)
    if not forms:
        print("No forms found.")
        return

    for idx, form in enumerate(forms, start=1):
        print(f"\nForm #{idx}")
        print(f" Action : {form['action']}")
        print(f" Method : {form['method'].upper()}")
        print(" Inputs :")
        for name in form["inputs"]:
            print(f"   - {name}")


if __name__ == "__main__":
    target_url = input("Enter target URL: ").strip()
    print_forms(target_url)
