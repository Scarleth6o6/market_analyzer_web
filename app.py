# ===== 1. IMPORTS BÁSICOS =====
from flask import Flask, render_template, request, jsonify
import json
import os
import sys
from datetime import datetime
from typing import Dict, List, Any, Optional

# ===== 2. CREAR APLICACIÓN FLASK =====
app = Flask(__name__)

# ===== 3. CONFIGURACIÓN DE RUTAS Y SETUP =====

# Configurar rutas UNA VEZ al inicio
current_dir = os.path.dirname(os.path.abspath(__file__))
desktop_dir = os.path.dirname(current_dir)
market_analyzer_dir = os.path.join(desktop_dir, 'market_analyzer')

# Agregar al path
sys.path.insert(0, market_analyzer_dir)
sys.path.insert(0, desktop_dir)

# ===== 4. CONSTANTES Y CONFIGURACIÓN =====
EVENTS_FILE = 'data/events.json'
DEFAULT_AREA = "Edmonton"
DEFAULT_BUSINESS_TYPE = "entertainment"
INTERNATIONAL_DAYS_FILE = os.path.join(current_dir, 'data', 'commercial_events.json')

# ===== 5. FUNCIONES AUXILIARES CENTRALIZADAS =====

def load_json_file(filepath: str, default: Any = None) -> Any:
    """Carga cualquier archivo JSON de manera segura"""
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    return default if default is not None else []

def load_events() -> List[Dict]:
    """Carga eventos desde el archivo JSON"""
    return load_json_file(EVENTS_FILE, [])

def load_international_days() -> List[Dict]:
    """Carga días internacionales"""
    return load_json_file(INTERNATIONAL_DAYS_FILE, [])

def convert_to_serializable(obj: Any) -> Any:
    """Convierte objetos a tipos serializables para JSON"""
    if hasattr(obj, 'item'):  # Para numpy types
        return obj.item()
    elif hasattr(obj, '__dict__'):  # Para objetos
        return {k: convert_to_serializable(v) for k, v in obj.__dict__.items()}
    elif isinstance(obj, dict):
        return {k: convert_to_serializable(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple, set)):
        return [convert_to_serializable(item) for item in obj]
    return obj

def clean_recommendation(recommendation: Dict) -> Dict:
    """Limpia una recomendación para serialización"""
    return {k: convert_to_serializable(v) for k, v in recommendation.items()}

# ===== 6. SETUP DE ANÁLISIS (UNA SOLA VEZ) =====
def setup_analysis_module():
    """Configura el módulo de análisis una sola vez"""
    try:
        from market_analyzer.demographics.profiler import (
            get_demographic_profile, 
            analyze_demographic_opportunities
        )
        from market_analyzer.cultural_calendar.cultural_calendar import (
            find_events_for_opportunities,
            generate_timeline_data
        )
        from market_analyzer.business.recommendation_engine import (
            generate_business_recommendations
        )

        def perform_analysis(area_name: str, business_type: str, 
                           target_month: Optional[str] = None) -> Dict:
            """Realiza el análisis completo del mercado"""
            print(f"🔍 Analizando: {area_name} para {business_type}")
            
            profile = get_demographic_profile(area_name, True)
            opportunities = analyze_demographic_opportunities(profile)
            cultural_events = find_events_for_opportunities(opportunities, target_month)
            recommendations = generate_business_recommendations(business_type, cultural_events)
            
            print(f"✅ Análisis completado: {len(recommendations)} recomendaciones")
            
            return {
                'profile': {
                    'area_name': profile.get('area_name'),
                    'total_population': profile.get('total_population'),
                    'ethnic_groups_count': len(profile.get('ethnic_composition', {})),
                    'data_source': profile.get('data_source', 'Statistics Canada 2021')
                },
                'opportunities': opportunities,
                'cultural_events': cultural_events,
                'recommendations': recommendations,
                'analysis_summary': {
                    'total_recommendations': len(recommendations),
                    'high_priority_count': sum(1 for r in recommendations if r.get('priority') == 'high'),
                    'source': 'market_analyzer_integrated'
                }
            }
        
        return perform_analysis, True
        
    except ImportError as e:
        print(f"❌ Error en imports: {e}")
        
        # Método alternativo simplificado
        def fallback_analysis(area_name: str, business_type: str, 
                            target_month: Optional[str] = None) -> Dict:
            return {
                'area': area_name,
                'business': business_type,
                'status': 'fallback_mode',
                'recommendations': [],
                'error': 'Analysis module not available'
            }
        
        return fallback_analysis, False

# Inicializar UNA VEZ
full_market_analysis, ANALYSIS_AVAILABLE = setup_analysis_module()

# ===== 7. FUNCIONES DE DATOS COMPARTIDAS =====

def get_all_data_sources() -> Dict[str, Any]:
    """Obtiene datos de todas las fuentes en una sola llamada"""
    
    # Guardar directorio actual
    original_dir = os.getcwd()
    market_data = None
    
    try:
        if ANALYSIS_AVAILABLE:
            # Cambiar al directorio market_analyzer donde está el CSV
            os.chdir(market_analyzer_dir)
            print(f"📁 Cambiando a directorio: {market_analyzer_dir}")
            
            # 1. Análisis principal (ahora encontrará el CSV)
            market_data = full_market_analysis(DEFAULT_AREA, DEFAULT_BUSINESS_TYPE)
            recommendations = [clean_recommendation(r) for r in market_data.get('recommendations', [])]
        else:
            recommendations = []
            market_data = {}
            
    except Exception as e:
        print(f"❌ Error en análisis: {e}")
        recommendations = []
        market_data = {}
        
    finally:
        # VOLVER al directorio original (IMPORTANTE para las otras rutas)
        os.chdir(original_dir)
        print(f"📁 Volviendo a directorio: {original_dir}")
    
    # 2. Datos de usuarios
    user_suggestions = load_events()
    
    # 3. Días internacionales
    international_days = load_international_days()
    
    return {
        'market_recommendations': recommendations,
        'user_suggestions': user_suggestions,
        'international_days': international_days,
        'market_analysis': market_data
    }

# ===== 8. RUTAS OPTIMIZADAS =====

@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html', events=load_events())

@app.route('/suggest', methods=['POST'])
def suggest_event():
    """Endpoint para recibir sugerencias de eventos"""
    try:
        new_event = {
            'ethnicity': request.form['ethnicity'],
            'event_name': request.form['event_name'],
            'event_type': request.form['event_type'],
            'decade': request.form.get('decade', ''),
            'season_type': request.form.get('season_type', ''),
            'description': request.form['description'],
            'months': [int(m) for m in request.form['months'].split(',')],
            'suggested_by': request.form.get('email', 'Anonymous'),
            'timestamp': datetime.now().isoformat(),
            'status': 'pending'
        }
        
        events = load_events()
        events.append(new_event)
        
        with open(EVENTS_FILE, 'w', encoding='utf-8') as f:
            json.dump(events, f, indent=2, ensure_ascii=False)
        
        return jsonify({'success': True, 'message': '¡Evento sugerido! Será revisado.'})
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@app.route('/analyze-suggestions')
def analyze_suggestions():
    """Versión simplificada del análisis"""
    if not ANALYSIS_AVAILABLE:
        return jsonify({'success': False, 'message': 'Market Analyzer no disponible'})
    
    try:
        data = get_all_data_sources()
        
        response = {
            'success': True,
            'market_recommendations': data['market_recommendations'],
            'user_suggestions': data['user_suggestions'],
            'counts': {
                'market': len(data['market_recommendations']),
                'users': len(data['user_suggestions']),
                'total': len(data['market_recommendations']) + len(data['user_suggestions'])
            }
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'market_recommendations': [],
            'user_suggestions': []
        })

@app.route('/combined-recommendations')
def combined_recommendations():
    """Combina todas las fuentes de recomendaciones"""
    try:
        data = get_all_data_sources()
        
        all_events = [
            *[{'source': 'market_analysis', **r} for r in data['market_recommendations']],
            *[{'source': 'user_suggestion', **s} for s in data['user_suggestions']],
            *[{'source': 'international_day', **d} for d in data['international_days'][:5]]
        ]
        
        response = {
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'sources': {
                'market_analysis': len(data['market_recommendations']) > 0,
                'user_suggestions': len(data['user_suggestions']) > 0,
                'international_days': len(data['international_days']) > 0
            },
            'summary': {
                'total_recommendations': len(data['market_recommendations']),
                'user_suggestions': len(data['user_suggestions']),
                'international_events': len(data['international_days'])
            },
            'market_recommendations': data['market_recommendations'],
            'user_suggestions': data['user_suggestions'],
            'international_days': data['international_days'][:10],
            'all_events_combined': all_events
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'market_recommendations': [],
            'user_suggestions': []
        })

# ===== 9. EJECUCIÓN =====
if __name__ == '__main__':
    os.makedirs('data', exist_ok=True)
    
    print(f"\n{'='*50}")
    print("🌐 SERVIDOR FLASK INICIANDO")
    print(f"✅ Analysis disponible: {ANALYSIS_AVAILABLE}")
    print(f"📡 URL: http://localhost:5000/")
    print(f"{'='*50}\n")
    
    app.run(debug=True, port=5000)