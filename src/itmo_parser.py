import os
import time

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def download_with_selenium_headless():
    """
    selenium в скрытом режиме
    """
    download_folder = os.path.abspath("./downloads/")
    os.makedirs(download_folder, exist_ok=True)

    # имя файла
    target_filename = "10033-abit.pdf"
    target_filepath = os.path.join(download_folder, target_filename)

    # удаляем существующий файл если есть
    if os.path.exists(target_filepath):
        try:
            os.remove(target_filepath)
        except Exception as e:
            print(f"Не удалось удалить старый файл: {e}")
    
    # настройки chrome для скрытой работы
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    
    # дополнительные опции для стабильности
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    
    prefs = {
        "download.default_directory": download_folder,
        "download.prompt_for_download": False,
        "plugins.always_open_pdf_externally": True
    }
    chrome_options.add_experimental_option("prefs", prefs)
    
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        # print("загружаем страницу в скрытом режиме...")
        driver.get("https://abit.itmo.ru/program/master/ai")
        
        # остальной код такой же как раньше
        wait = WebDriverWait(driver, 15)
        
        selectors = [
            (By.XPATH, "//button[contains(text(), 'Скачать учебный план')]"),
            (By.CSS_SELECTOR, ".StudyPlan_plan__button__R_2QR button"),
        ]
        
        button = None
        for by, selector in selectors:
            try:
                button = wait.until(EC.element_to_be_clickable((by, selector)))
                # print(f"✓ кнопка найдена в headless режиме")
                break
            except:
                continue
        
        if button:
            files_before = set(os.listdir(download_folder))
            
            # print("кликаем по кнопке в headless режиме...")
            button.click()
            
            # ждем скачивание
            for i in range(30):
                time.sleep(1)
                files_after = set(os.listdir(download_folder))
                new_files = files_after - files_before
                
                pdf_files = [f for f in new_files if f.endswith('.pdf')]
                if pdf_files:
                    print(f"Учебный план скачан и обновлен.")
                    return os.path.join(download_folder, pdf_files[0])
                
                if i % 5 == 0:  # выводим каждые 5 секунд
                    print(f"ожидание скачивания... {i+1}/30")
            
            print("❌ файл не скачался")
            return None
        else:
            print("❌ кнопка не найдена")
            return None
            
    except Exception as e:
        print(f"ошибка в headless режиме: {e}")
        return None
    finally:
        driver.quit()
