from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import time

def execute_mermaid(diagram_code):
    options = Options()
    options.add_argument("--headless")
    service = Service('/path/to/chromedriver')
    driver = webdriver.Chrome(service=service, options=options)

    html_content = f"""
    <html>
    <head>
        <script type="module">
            import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs';
            mermaid.initialize({{ startOnLoad: true }});
        </script>
    </head>
    <body>
        <div class="mermaid">
            {diagram_code}
        </div>
    </body>
    </html>
    """
    
    driver.get("data:text/html;charset=utf-8," + html_content)
    time.sleep(2)  # Wait for rendering
    screenshot = driver.get_screenshot_as_png()
    driver.quit()
    return screenshot

# Example Mermaid diagram
diagram_code = """
graph TD;
    A-->B;
    A-->C;
    B-->D;
    C-->D;
"""

execute_mermaid(diagram_code)
