import requests
from bs4 import BeautifulSoup
import json
import os
from datetime import datetime
import time

def scrape_international_days_by_month():
    """Scraper que obtiene eventos internacionales organizados por mes"""
    
    # Base URL para cada mes
    BASE_URL = "https://www.diainternacionalde.com/mes/"
    
    # Nombres de meses en español (como aparecen en la URL)
    MESES = [
        'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
        'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'
    ]
    
    # Mapeo de meses a números
    MES_A_NUMERO = {
        'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4,
        'mayo': 5, 'junio': 6, 'julio': 7, 'agosto': 8,
        'septiembre': 9, 'octubre': 10, 'noviembre': 11, 'diciembre': 12
    }
    
    all_events_by_month = {}
    all_events_flat = []
    
    print(f"📅 Iniciando scraping de eventos por mes...")
    
    for mes in MESES:
        try:
            url = f"{BASE_URL}{mes}"
            print(f"\n🔍 Procesando {mes.capitalize()}...")
            
            response = requests.get(url)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Buscar la sección principal de eventos del mes
            events_section = soup.find('section', id='dias-internacionales-list')
            if not events_section:
                events_section = soup.find('section', class_='diasInternacionalesMes')
            
            if not events_section:
                print(f"  ❌ No se encontró la sección de eventos para {mes}")
                continue
            
            month_events = []
            
            # Buscar todos los elementos que contengan eventos
            # Cada evento está en un elemento con clase probablemente 'diaInternacional' o similar
            event_elements = events_section.find_all(['section', 'article', 'li'], 
                                                   class_=lambda x: x and 'dia' in x.lower())
            
            # Si no encuentra por clase, buscar por estructura
            if not event_elements:
                # Buscar elementos que contengan fecha y enlace
                all_items = events_section.find_all(['section', 'li'])
                event_elements = [item for item in all_items 
                                if item.find('span') and item.find('a')]
            
            print(f"  ✅ Encontrados {len(event_elements)} eventos potenciales")
            
            for element in event_elements:
                try:
                    # Extraer la fecha (está en un <span> sin clase)
                    date_span = element.find('span')
                    if not date_span:
                        continue
                    
                    date_text = date_span.text.strip()
                    
                    # Extraer el enlace y nombre del evento
                    event_link = element.find('a', href=lambda x: x and x.startswith('/ficha/'))
                    if not event_link:
                        continue
                    
                    event_name = event_link.text.strip()
                    event_url = f"https://www.diainternacionalde.com{event_link['href']}"
                    
                    # Limpiar y procesar la fecha
                    # Formato esperado: "1 de enero" o "1"
                    day_number = None
                    
                    # Intentar extraer el número del día
                    import re
                    day_match = re.search(r'(\d{1,2})', date_text)
                    if day_match:
                        day_number = int(day_match.group(1))
                    
                    # Si solo tiene número, usamos ese día
                    if day_number and len(date_text) < 5:
                        month_num = MES_A_NUMERO[mes]
                        full_date = f"{day_number}/{month_num}/2024"
                    else:
                        # Ya tiene el mes en el texto
                        full_date = date_text
                    
                    # Crear objeto del evento
                    event_data = {
                        'name': event_name,
                        'date_text': date_text,
                        'day': day_number,
                        'month': mes,
                        'month_number': MES_A_NUMERO[mes],
                        'type': 'international_day',
                        'timestamp': datetime.now().isoformat()
                    }
                    
                    month_events.append(event_data)
                    all_events_flat.append(event_data)
                    
                except Exception as e:
                    print(f"  ⚠️ Error procesando evento: {e}")
                    continue
            
            all_events_by_month[mes] = {
                'month_name': mes.capitalize(),
                'month_number': MES_A_NUMERO[mes],
                'total_events': len(month_events),
                'events': month_events,
                'source_url': url
            }
            
            print(f"  ✅ {mes.capitalize()}: {len(month_events)} eventos procesados")
            
            # Pausa para no sobrecargar el servidor
            time.sleep(1)
            
        except Exception as e:
            print(f"  ❌ Error procesando {mes}: {e}")
            continue
    
    # Guardar resultados
    os.makedirs('data', exist_ok=True)
    
    # Guardar por mes
    with open('data/international_days_by_month.json', 'w', encoding='utf-8') as f:
        json.dump(all_events_by_month, f, indent=2, ensure_ascii=False)
    
    # Guardar todos los eventos en una lista plana
    with open('data/international_days_flat.json', 'w', encoding='utf-8') as f:
        json.dump(all_events_flat, f, indent=2, ensure_ascii=False)
    
    # Estadísticas
    total_events = len(all_events_flat)
    print(f"\n{'='*60}")
    print(f"📊 ESTADÍSTICAS FINALES:")
    print(f"{'='*60}")
    print(f"✅ Total de eventos encontrados: {total_events}")
    print(f"✅ Meses procesados: {len(all_events_by_month)}")
    print(f"\n📅 Eventos por mes:")
    for mes, data in all_events_by_month.items():
        print(f"  • {mes.capitalize()}: {data['total_events']} eventos")
    
    print(f"\n🎯 EJEMPLOS DE EVENTOS:")
    for event in all_events_flat[:10]:
        print(f"  - {event['date_text']}: {event['name']}")
    
    return all_events_by_month, all_events_flat


def scrape_with_alternative_method():
    """Método alternativo si el anterior falla"""
    
    MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
             'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
    
    MES_A_NUMERO = {
        'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4,
        'mayo': 5, 'junio': 6, 'julio': 7, 'agosto': 8,
        'septiembre': 9, 'octubre': 10, 'noviembre': 11, 'diciembre': 12
    }
    
    all_events = []
    
    for mes in MESES:
        try:
            url = f"https://www.diainternacionalde.com/mes/{mes}"
            print(f"\n🔍 Alternativo - Procesando {mes}...")
            
            response = requests.get(url)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Buscar todos los enlaces que apunten a fichas
            event_links = soup.find_all('a', href=lambda x: x and x.startswith('/ficha/'))
            
            for link in event_links:
                # Buscar el span con la fecha (generalmente antes o después del enlace)
                parent = link.parent
                date_span = parent.find('span')
                
                if date_span:
                    event_data = {
                        'name': link.text.strip(),
                        'date_text': date_span.text.strip(),
                        'month': mes,
                        'month_number': MES_A_NUMERO[mes],
                        'url': f"https://www.diainternacionalde.com{link['href']}",
                        'type': 'international_day'
                    }
                    
                    # Extraer día si está en el texto de la fecha
                    import re
                    day_match = re.search(r'(\d{1,2})', event_data['date_text'])
                    if day_match:
                        event_data['day'] = int(day_match.group(1))
                    
                    all_events.append(event_data)
            
            print(f"  ✅ {mes}: {len([e for e in all_events if e['month'] == mes])} eventos")
            time.sleep(0.5)
            
        except Exception as e:
            print(f"  ❌ Error en {mes}: {e}")
    
    # Guardar
    with open('data/international_days_alternative.json', 'w', encoding='utf-8') as f:
        json.dump(all_events, f, indent=2, ensure_ascii=False)
    
    return all_events


def get_commercial_events():
    """Obtiene eventos con potencial comercial de los scrapeados"""
    try:
        # Primero intentar con el método principal
        monthly_data, flat_data = scrape_international_days_by_month()
        events_source = flat_data
    except:
        # Si falla, usar método alternativo
        print("\n⚠️ Usando método alternativo...")
        events_source = scrape_with_alternative_method()
    
    # Filtro para eventos comerciales (usando tu función existente)
    commercial_events = filter_commercial_events(events_source)
    
    print(f"\n🛍️ EVENTOS COMERCIALES IDENTIFICADOS: {len(commercial_events)}")
    
    # Guardar eventos comerciales
    with open('data/commercial_events.json', 'w', encoding='utf-8') as f:
        json.dump(commercial_events, f, indent=2, ensure_ascii=False)
    
    return commercial_events


# Función filter_commercial_events actualizada para trabajar con la nueva estructura
def filter_commercial_events(all_events):
    """Filtra eventos con potencial comercial"""
    
    COMMERCIAL_KEYWORDS = [
        'comida', 'gastronomía', 'culinario', 'restaurante', 'chef',
        'compras', 'shopping', 'moda', 'ropa', 'zapatos', 'joyería',
        'entretenimiento', 'cine', 'música', 'baile', 'teatro',
        'tecnología', 'internet', 'redes sociales', 'smartphone',
        'bebidas', 'café', 'chocolate', 'vino', 'cerveza',
        'deportes', 'fitness', 'yoga', 'ejercicio',
        'belleza', 'cosméticos', 'spa', 'peluquería'
    ]
    
    NON_COMMERCIAL_KEYWORDS = [
        'pachamama', 'tierra', 'ecológico', 'medio ambiente', 'naturaleza',
        'espiritual', 'religioso', 'fe', 'oración', 'meditación',
        'conciencia', 'solidaridad', 'voluntariado', 'activismo',
        'protesta', 'reivindicación', 'derechos humanos'
    ]
    
    commercial_events = []
    
    for event in all_events:
        event_name = event.get('name', '').lower()
        
        # Excluir eventos no comerciales
        if any(keyword in event_name for keyword in NON_COMMERCIAL_KEYWORDS):
            continue
            
        # Incluir eventos comerciales
        if any(keyword in event_name for keyword in COMMERCIAL_KEYWORDS):
            event['commercial_potential'] = 'high'
            commercial_events.append(event)
        else:
            # Evaluar manualmente eventos neutrales
            event['commercial_potential'] = 'medium'
            commercial_events.append(event)
    
    return commercial_events


# Ejecutar
if __name__ == '__main__':
    print("🌐 INICIANDO SCRAPER DE EVENTOS INTERNACIONALES")
    print("="*60)
    
    commercial_events = get_commercial_events()
    
    print(f"\n✅ SCRAPING COMPLETADO")
    print(f"📁 Archivos guardados en carpeta 'data/'")
    print(f"   • international_days_by_month.json")
    print(f"   • international_days_flat.json")
    print(f"   • commercial_events.json")