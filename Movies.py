import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

def scrape_imdb_top_250(headless=False):
    """
    Scrapes the Top 250 movies from IMDb and saves them to a CSV file.
    """
    
    # --- Setup Chrome Options for Stability ---
    chrome_options = Options()
    
    if headless:
        chrome_options.add_argument("--headless=new") # Updated syntax for newer Chrome versions
    
    # Anti-detection and Stability arguments (Fixes the "DevTools" crash)
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    
    # Keeps the browser open if the script finishes or crashes (helps debugging)
    chrome_options.add_experimental_option("detach", True)

    print("Initializing Chrome WebDriver...")
    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
    except Exception as e:
        print(f"Error initializing driver: {e}")
        return

    movies_data = []

    try:
        url = "https://www.imdb.com/chart/top/"
        print(f"Accessing {url}...")
        
        driver.get(url)
        
        # Increase wait time slightly to ensure full load
        time.sleep(5) 

        print("Extracting movie details...")
        # Updated Selector strategy to be more robust
        movie_elements = driver.find_elements(By.CSS_SELECTOR, "li.ipc-metadata-list-summary-item")

        if not movie_elements:
            print("No movie elements found on the page. IMDb might have changed the layout or blocked the bot.")

        for index, item in enumerate(movie_elements[:250]):
            try:
                # 1. Extract Title and Rank
                title_element = item.find_element(By.CSS_SELECTOR, "h3.ipc-title__text").text
                # Handle cases where rank might not be present in the text
                if ". " in title_element:
                    parts = title_element.split('. ', 1)
                    rank = parts[0]
                    title = parts[1]
                else:
                    rank = str(index + 1)
                    title = title_element

                # 2. Extract Metadata (Year)
                metadata_items = item.find_elements(By.CSS_SELECTOR, "span.cli-title-metadata-item")
                year = metadata_items[0].text if metadata_items else "N/A"
                
                # 3. Extract Rating
                try:
                    rating_element = item.find_element(By.CSS_SELECTOR, "span.ipc-rating-star").text
                    rating = rating_element.split()[0] if rating_element else "N/A"
                except:
                    rating = "N/A"

                movies_data.append({
                    "Rank": rank,
                    "Title": title,
                    "Year": year,
                    "IMDb Rating": rating
                })
                
            except Exception as e:
                # Silent continue to keep the loop running even if one fails
                continue

        print(f"Successfully scraped {len(movies_data)} movies.")

    except Exception as e:
        print(f"An error occurred during execution: {e}")

    finally:
        # Only close if we successfully finished, otherwise keep open to see error
        if movies_data:
            driver.quit()
        else:
            print("Browser left open for debugging.")

    # --- Data Export ---
    if movies_data:
        df = pd.DataFrame(movies_data)
        output_filename = "imdb_top_250.csv"
        df.to_csv(output_filename, index=False)
        print(f"Data saved to {output_filename}")
        print("\nPreview:")
        print(df.head())
    else:
        print("No data was extracted.")

if __name__ == "__main__":
    # Run with headless=False to see the browser (helps debug crashes)
    scrape_imdb_top_250(headless=True)