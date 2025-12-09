import requests
from bs4 import BeautifulSoup
import json
import re

def scrape_section_specific():
    """Scraper que solo busca en la sección de celebraciones"""
    url = "https://www.diainternacionalde.com/temas/celebraciones"
    
    try:
        response = requests.get(url)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        international_days = []
        
        # ✅ ESTRATEGIA MEJORADA: Limitar a la sección específica
        celebration_section = soup.find('section', class_='diasInternacionalesMes')
        
        if not celebration_section:
            print("❌ No se encontró la sección de celebraciones")
            return []
        
        print("✅ Sección de celebraciones encontrada")
        
        # Buscar spans DENTRO de la sección (no en toda la página)
        date_spans = celebration_section.find_all('span')
        print(f"📅 Spans en sección: {len(date_spans)}")
        
        for span in date_spans:
            # Filtrar spans que parecen fechas (contienen números/meses)
            span_text = span.text.strip()
            if any(char.isdigit() for char in span_text) and len(span_text) > 3:
                
                # Buscar el evento asociado (probablemente en un <a> cercano)
                event_link = span.find_next('a')
                if event_link and event_link.get('href'):
                    event_data = {
                        'name': event_link.text.strip(),
                        'date': span_text,
                        'url': event_link['href'],
                        'type': 'international_day'
                    }
                    
                    # Evitar duplicados
                    if not any(day['name'] == event_data['name'] for day in international_days):
                        international_days.append(event_data)
        
        # ✅ APLICAR FILTRO COMERCIAL

    except Exception as e:
        print(f"❌ Error: {e}")
        return []
# Al final de tu función scrape_international_days_improved():
def save_for_integration(international_days):
    """Guarda días internacionales en formato para integración con Flask"""
    
    # Convertir a formato compatible con tu sistema
    formatted_events = []
    for day in international_days:
        formatted_events.append({
            'event_name': day.get('name', ''),
            'description': f"Día Internacional: {day.get('name', '')}",
            'event_type': 'commercial',
            'ethnicity': 'international',
            'source': 'diainternacionalde.com',
            'commercial_potential': 'high',
            'tags': ['international', 'commercial', 'global']
        })
    
    # Guardar en formato JSON para Flask
    output_path = os.path.join('data', 'international_days_formatted.json')
    os.makedirs('data', exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(formatted_events, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Días internacionales formateados y guardados en: {output_path}")
    return formatted_events
# Ejecutar
scrape_section_specific()