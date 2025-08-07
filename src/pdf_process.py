import os
import pdfplumber
import pandas as pd


def read_pdf_tables(pdf_path):
    """
    читаем таблицы с помощью pdfplumber
    """
    all_tables = []
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            # print(f"страниц в pdf: {len(pdf.pages)}")
            
            for page_num, page in enumerate(pdf.pages):
                # print(f"обрабатываем страницу {page_num + 1}")
                
                # извлекаем таблицы
                tables = page.extract_tables()
                
                if tables:
                    for i, table in enumerate(tables):
                        # проверяем что таблица не пустая
                        if table and len(table) > 1:
                            # создаем dataframe
                            df = pd.DataFrame(table[1:], columns=table[0])
                            
                            # убираем пустые строки и столбцы
                            df = df.dropna(how='all').dropna(axis=1, how='all')
                            
                            all_tables.append({
                                'page': page_num + 1,
                                'table_num': i + 1,
                                'data': df
                            })
                            
                            # print(f"найдена таблица {i+1} на странице {page_num+1}")
                            # print(f"размер: {df.shape}")
                            # print(df.head())
                            # print("-" * 50)
                else:
                    # print(f"на странице {page_num + 1} таблицы не найдены")
                    
                    # попробуем извлечь текст для отладки
                    text = page.extract_text()
                    # if text:
                    #     print("найден текст (первые 200 символов):")
                    #     print(text[:200])
                    #     print("-" * 50)
                        
    except Exception as e:
        print(f"ошибка при чтении pdf: {e}")
        
    return all_tables

def find_rows_with_words(df, column, words, case_sensitive=False):
    """
    находим индексы строк которые содержат слово 'блок'
    """
    if isinstance(words, str):
        words = [words]  # превращаем в список если передали одно слово
    
    # создаем маску для поиска
    if case_sensitive:
        mask = df[column].astype(str).str.contains('|'.join(words), na=False)
    else:
        mask = df[column].astype(str).str.contains('|'.join(words), case=False, na=False)
    
    # возвращаем индексы
    return df[mask].index.tolist()

def assign_blocks_vectorized(df, indices):
    """
    векторизованное присвоение блоков
    """
    df_result = df.copy()
    df_result['блок'] = None
    
    # сортируем индексы
    sorted_indices = sorted(indices)
    
    # создаем интервалы для каждого блока
    for i, header_idx in enumerate(sorted_indices):
        # определяем начало и конец блока
        start_idx = header_idx + 1
        
        if i + 1 < len(sorted_indices):
            end_idx = sorted_indices[i + 1] - 1
        else:
            end_idx = df_result.index.max()
        
        # получаем название блока
        block_name = df_result.loc[header_idx, 'discipline_name']
        
        # присваиваем всем строкам в интервале
        mask = (df_result.index >= start_idx) & (df_result.index <= end_idx)
        df_result.loc[mask, 'блок'] = block_name
        
        # print(f"блок '{block_name}': строки {start_idx}-{end_idx}")
    
    return df_result

def process_pdf_file(pdf_path):
    """
    Обрабатывает PDF файл и сохраняет данные в CSV
    """
    os.makedirs("data", exist_ok=True)
    
    # читаем таблицы из PDF
    tables = read_pdf_tables(pdf_path)
    
    if not tables:
        raise ValueError("Не удалось извлечь таблицы из PDF файла")
    
    # Задаем колонки
    for table in tables:
        table['data'].columns = ['semestr', 'discipline_name', 'z_ed', 'hours']
    
    # Объединяем все полученные таблицы
    df = pd.concat([table['data'] for table in tables], ignore_index=True)
    
    # Находим строки с блоками
    words_to_find = ['блок']
    indices = find_rows_with_words(df, 'discipline_name', words_to_find)
    
    # Присваиваем блоки
    df_with_blocks = assign_blocks_vectorized(df, indices)
    
    # Фильтруем только строки с семестрами
    df_with_blocks = df_with_blocks[df_with_blocks['semestr'].str.contains('1|2|3|4|5|6|7|8|9|10')]
    df_with_blocks = df_with_blocks[['semestr', 'блок', 'discipline_name', 'z_ed', 'hours']]
    
    # Сохраняем в CSV
    df_with_blocks.to_csv('data/study_plan.csv', index=False)
    
    return df_with_blocks