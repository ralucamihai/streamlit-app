import streamlit as st
import pandas as pd
import math
from io import BytesIO
from datetime import datetime

# Configurare pagină
st.set_page_config(
    page_title="Calculator Toleranțe Geometrice", 
    layout="wide",
    page_icon="📏"
)

# CSS personalizat
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 20px;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 30px;
    }
    .info-box {
        background-color: #f0f2f6;
        color: black; 
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #667eea;
        margin: 10px 0;
    }
    .info-box h3 {
        color: #667eea !important; /* Asigură că titlurile rămân vizibile */
    }
    .formula-box {
        background-color: #fff;
        padding: 15px;
        border: 2px solid #667eea;
        border-radius: 8px;
        font-family: 'Courier New', monospace;
        margin: 10px 0;
        color: black; /* Asigură lizibilitatea în formula box */
    }
</style>
""", unsafe_allow_html=True)

# Tabel toleranțe ISO 2768-1 (medium - m)
TOLERANTE_DIMENSIONALE = {
    'f': {  # fine
        (0, 3): 0.05,
        (3, 6): 0.05,
        (6, 30): 0.1,
        (30, 120): 0.15,
        (120, 400): 0.2,
        (400, 1000): 0.3,
    },
    'm': {  # medium
        (0, 3): 0.1,
        (3, 6): 0.1,
        (6, 30): 0.2,
        (30, 120): 0.3,
        (120, 400): 0.5,
        (400, 1000): 0.8,
    },
    'c': {  # coarse
        (0, 3): 0.2,
        (3, 6): 0.3,
        (6, 30): 0.5,
        (30, 120): 0.8,
        (120, 400): 1.2,
        (400, 1000): 2.0,
    },
    'v': {  # very coarse
        (0, 3): 0.5,
        (3, 6): 0.5,
        (6, 30): 1.0,
        (30, 120): 1.5,
        (120, 400): 2.5,
        (400, 1000): 4.0,
    }
}

# Toleranțe geometrice ISO 2768-2
TOLERANTE_GEOMETRICE = {
    'H': {  # Rectitudine și Planitate
        (0, 10): 0.02,
        (10, 30): 0.05,
        (30, 100): 0.1,
        (100, 300): 0.2,
        (300, 1000): 0.3,
    },
    'K': {
        (0, 10): 0.05,
        (10, 30): 0.1,
        (30, 100): 0.2,
        (100, 300): 0.4,
        (300, 1000): 0.6,
    },
    'L': {
        (0, 10): 0.1,
        (10, 30): 0.2,
        (30, 100): 0.4,
        (100, 300): 0.8,
        (300, 1000): 1.2,
    }
}

def gaseste_toleranta_dimensionala(dimensiune, clasa_precizie):
    """Găsește toleranța dimensională din tabel ISO 2768-1."""
    tabel = TOLERANTE_DIMENSIONALE.get(clasa_precizie, TOLERANTE_DIMENSIONALE['m'])
    
    for interval, toleranta in tabel.items():
        if interval[0] <= dimensiune < interval[1]:
            return toleranta
    return tabel[list(tabel.keys())[-1]]

def gaseste_toleranta_geometrica(dimensiune, clasa_toleranta):
    """Găsește toleranța geometrică din tabel ISO 2768-2."""
    tabel = TOLERANTE_GEOMETRICE.get(clasa_toleranta, TOLERANTE_GEOMETRICE['H'])
    
    for interval, toleranta in tabel.items():
        if interval[0] <= dimensiune <= interval[1]:
            return toleranta
    return tabel[list(tabel.keys())[-1]]

def calculeaza_tolerante(dimensiune, clasa_precizie, clasa_toleranta_geom):
    """
    Calculează toate toleranțele pentru o dimensiune.
    
    Formule utilizate:
    - Dimensiune_max = Dimensiune_nominală + (Toleranță_dimensională / 2)
    - Dimensiune_min = Dimensiune_nominală - (Toleranță_dimensională / 2)
    - Toleranță_totală = Dimensiune_max - Dimensiune_min
    """
    toleranta_dim = gaseste_toleranta_dimensionala(dimensiune, clasa_precizie)
    toleranta_geom = gaseste_toleranta_geometrica(dimensiune, clasa_toleranta_geom)
    
    dim_max = dimensiune + toleranta_dim / 2
    dim_min = dimensiune - toleranta_dim / 2
    
    return {
        'dimensiune_nominala': dimensiune,
        'toleranta_dimensionala': toleranta_dim,
        'dimensiune_maxima': dim_max,
        'dimensiune_minima': dim_min,
        'toleranta_geometrica': toleranta_geom,
        'clasa_precizie': clasa_precizie.upper(),
        'clasa_toleranta_geom': clasa_toleranta_geom
    }

def genereaza_raport_pdf(rezultat):
    """Generează un raport text cu rezultatele calculului."""
    # Atenție: folosim direct datetime.now() deoarece funcția genereaza_raport_pdf este apelată în contextul modulului principal.
    raport = f"""
╔══════════════════════════════════════════════════════════════╗
║             RAPORT CALCUL TOLERANȚE GEOMETRICE               ║
║                        ISO 2768-1 & ISO 2768-2               ║
╚══════════════════════════════════════════════════════════════╝

Data generării: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}

───────────────────────────────────────────────────────────────
1. DATE DE INTRARE
───────────────────────────────────────────────────────────────
    • Dimensiune nominală:           {rezultat['dimensiune_nominala']:.2f} mm
    • Clasa de precizie:             {rezultat['clasa_precizie']}
    • Clasa toleranță geometrică:    {rezultat['clasa_toleranta_geom']}

───────────────────────────────────────────────────────────────
2. REZULTATE CALCUL - TOLERANȚE DIMENSIONALE
───────────────────────────────────────────────────────────────
    • Toleranță dimensională:        ±{rezultat['toleranta_dimensionala']/2:.3f} mm
    • Dimensiune maximă:             {rezultat['dimensiune_maxima']:.3f} mm
    • Dimensiune minimă:             {rezultat['dimensiune_minima']:.3f} mm
    • Interval acceptabil:           [{rezultat['dimensiune_minima']:.3f}, {rezultat['dimensiune_maxima']:.3f}] mm

───────────────────────────────────────────────────────────────
3. REZULTATE CALCUL - TOLERANȚE GEOMETRICE
───────────────────────────────────────────────────────────────
    • Toleranță geometrică:          {rezultat['toleranta_geometrica']:.3f} mm
    • Aplicabilă pentru:             Rectitudine, Planitate, Paralelism

───────────────────────────────────────────────────────────────
4. FORMULE UTILIZATE
───────────────────────────────────────────────────────────────
    Dimensiune_max = Dimensiune_nominală + (Toleranță_dim / 2)
                   = {rezultat['dimensiune_nominala']:.2f} + {rezultat['toleranta_dimensionala']/2:.3f}
                   = {rezultat['dimensiune_maxima']:.3f} mm

    Dimensiune_min = Dimensiune_nominală - (Toleranță_dim / 2)
                   = {rezultat['dimensiune_nominala']:.2f} - {rezultat['toleranta_dimensionala']/2:.3f}
                   = {rezultat['dimensiune_minima']:.3f} mm

───────────────────────────────────────────────────────────────
5. STANDARDE APLICATE
───────────────────────────────────────────────────────────────
    • ISO 2768-1: Toleranțe generale - Toleranțe pentru dimensiuni liniare
    • ISO 2768-2: Toleranțe generale - Toleranțe geometrice

───────────────────────────────────────────────────────────────
Generat cu: Calculator Toleranțe Geometrice v1.0
"""
    return raport

# ============================================================================
# INTERFAȚĂ UTILIZATOR
# ============================================================================

# Header
st.markdown("""
<div class='main-header'>
    <h1>📏 CALCULATOR TOLERANȚE GEOMETRICE ȘI DIMENSIONALE</h1>
    <p>Conform standardelor ISO 2768-1 și ISO 2768-2</p>
</div>
""", unsafe_allow_html=True)

# Tabs pentru organizare
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🏠 Calculator", 
    "📋 Date Intrare/Ieșire", 
    "📐 Formule", 
    "🔄 Algoritm", 
    "💡 Exemplu Utilizare",
    "📚 Documentație"
])

# ============================================================================
# TAB 1: CALCULATOR PRINCIPAL
# ============================================================================
with tab1:
    st.header("Calculator Principal")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        dimensiune = st.number_input(
            "📏 Dimensiune nominală (mm)",
            min_value=40.0,
            max_value=80.0,
            value=50.0,
            step=0.1,
            help="Dimensiunea nominală a piesei (interval: 40-80 mm)"
        )
    
    with col2:
        clasa_precizie = st.selectbox(
            "🎯 Clasa de precizie (ISO 2768-1)",
            options=['f', 'm', 'c', 'v'],
            index=1,
            format_func=lambda x: {
                'f': 'f - Fină (fine)',
                'm': 'm - Medie (medium)',
                'c': 'c - Grosieră (coarse)',
                'v': 'v - Foarte grosieră (very coarse)'
            }[x],
            help="Clasa de precizie pentru toleranțe dimensionale"
        )
    
    with col3:
        clasa_toleranta = st.selectbox(
            "⚙️ Clasa toleranță geometrică (ISO 2768-2)",
            options=['H', 'K', 'L'],
            index=0,
            format_func=lambda x: {
                'H': 'H - Precizie înaltă',
                'K': 'K - Precizie medie',
                'L': 'L - Precizie scăzută'
            }[x],
            help="Clasa de toleranță pentru elemente geometrice"
        )
    
    st.markdown("---")
    
    if st.button("🔍 CALCULEAZĂ TOLERANȚE", type="primary", use_container_width=True):
        rezultat = calculeaza_tolerante(dimensiune, clasa_precizie, clasa_toleranta)
        
        st.success("✅ Calcul finalizat cu succes!")
        
        # Rezultate
        st.subheader("📊 Rezultate Calcul")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📐 Toleranțe Dimensionale")
            st.metric("Dimensiune nominală", f"{rezultat['dimensiune_nominala']:.2f} mm")
            st.metric("Toleranță dimensională (±)", f"±{rezultat['toleranta_dimensionala']/2:.3f} mm")
            st.metric("Dimensiune maximă", f"{rezultat['dimensiune_maxima']:.3f} mm", 
                      delta=f"+{rezultat['toleranta_dimensionala']/2:.3f}")
            st.metric("Dimensiune minimă", f"{rezultat['dimensiune_minima']:.3f} mm",
                      delta=f"-{rezultat['toleranta_dimensionala']/2:.3f}")
        
        with col2:
            st.markdown("### 📏 Toleranțe Geometrice")
            st.metric("Clasa de precizie", rezultat['clasa_precizie'])
            st.metric("Clasa toleranță geometrică", rezultat['clasa_toleranta_geom'])
            st.metric("Toleranță geometrică", f"{rezultat['toleranta_geometrica']:.3f} mm")
            st.info(f"**Interval permis:** {rezultat['dimensiune_minima']:.3f} - {rezultat['dimensiune_maxima']:.3f} mm")
        
        # Tabel rezumat
        st.markdown("---")
        st.markdown("### 📋 Tabel Rezumat")
        
        df = pd.DataFrame([{
            'Parametru': 'Dimensiune nominală',
            'Valoare': f"{rezultat['dimensiune_nominala']:.2f} mm",
            'Tip': 'Date intrare'
        }, {
            'Parametru': 'Clasa de precizie',
            'Valoare': rezultat['clasa_precizie'],
            'Tip': 'Date intrare'
        }, {
            'Parametru': 'Clasa toleranță geometrică',
            'Valoare': rezultat['clasa_toleranta_geom'],
            'Tip': 'Date intrare'
        }, {
            'Parametru': 'Toleranță dimensională',
            'Valoare': f"±{rezultat['toleranta_dimensionala']/2:.3f} mm",
            'Tip': 'Date ieșire'
        }, {
            'Parametru': 'Dimensiune maximă',
            'Valoare': f"{rezultat['dimensiune_maxima']:.3f} mm",
            'Tip': 'Date ieșire'
        }, {
            'Parametru': 'Dimensiune minimă',
            'Valoare': f"{rezultat['dimensiune_minima']:.3f} mm",
            'Tip': 'Date ieșire'
        }, {
            'Parametru': 'Toleranță geometrică',
            'Valoare': f"{rezultat['toleranta_geometrica']:.3f} mm",
            'Tip': 'Date ieșire'
        }])
        
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # Buton descărcare raport
        raport = genereaza_raport_pdf(rezultat)
        st.download_button(
            label="📥 Descarcă Raport Complet (.txt)",
            data=raport,
            file_name=f"raport_tolerante_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain"
        )

# ============================================================================
# TAB 2: DATE INTRARE/IEȘIRE
# ============================================================================
with tab2:
    st.header("📋 Date de Intrare și Ieșire")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class='info-box'>
        <h3>📥 DATE DE INTRARE</h3>
        <p><strong>1. Dimensiune nominală (mm):</strong></p>
        <ul>
            <li>Tip: Valoare numerică</li>
            <li>Interval: 40.0 - 80.0 mm</li>
            <li>Descriere: Dimensiunea de bază a piesei geometrice</li>
            <li>Exemplu: 50.0 mm</li>
        </ul>
        
        <p><strong>2. Clasa de precizie:</strong></p>
        <ul>
            <li>Tip: Selector (f, m, c, v)</li>
            <li>Standard: ISO 2768-1</li>
            <li>Opțiuni:
                <ul>
                    <li><strong>f (fine)</strong> - Precizie fină</li>
                    <li><strong>m (medium)</strong> - Precizie medie</li>
                    <li><strong>c (coarse)</strong> - Precizie grosieră</li>
                    <li><strong>v (very coarse)</strong> - Precizie foarte grosieră</li>
                </ul>
            </li>
        </ul>
        
        <p><strong>3. Clasa toleranță geometrică:</strong></p>
        <ul>
            <li>Tip: Selector (H, K, L)</li>
            <li>Standard: ISO 2768-2</li>
            <li>Opțiuni:
                <ul>
                    <li><strong>H</strong> - Precizie înaltă</li>
                    <li><strong>K</strong> - Precizie medie</li>
                    <li><strong>L</strong> - Precizie scăzută</li>
                </ul>
            </li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class='info-box'>
        <h3>📤 DATE DE IEȘIRE</h3>
        
        <p><strong>1. Toleranță dimensională (±mm):</strong></p>
        <ul>
            <li>Descriere: Abaterea permisă față de dimensiunea nominală</li>
            <li>Calculată din: Tabelul ISO 2768-1</li>
            <li>Format: ±X.XXX mm</li>
        </ul>
        
        <p><strong>2. Dimensiune maximă (mm):</strong></p>
        <ul>
            <li>Descriere: Dimensiunea maximă acceptabilă a piesei</li>
            <li>Formula: Dim_nominală + (Toleranță/2)</li>
            <li>Format: XX.XXX mm</li>
        </ul>
        
        <p><strong>3. Dimensiune minimă (mm):</strong></p>
        <ul>
            <li>Descriere: Dimensiunea minimă acceptabilă a piesei</li>
            <li>Formula: Dim_nominală - (Toleranță/2)</li>
            <li>Format: XX.XXX mm</li>
        </ul>
        
        <p><strong>4. Toleranță geometrică (mm):</strong></p>
        <ul>
            <li>Descriere: Toleranța pentru caracteristici geometrice</li>
            <li>Aplicabilă pentru: Rectitudine, Planitate, Paralelism</li>
            <li>Calculată din: Tabelul ISO 2768-2</li>
            <li>Format: X.XXX mm</li>
        </ul>
        
        <p><strong>5. Interval permis:</strong></p>
        <ul>
            <li>Descriere: Domeniul de valori acceptabile</li>
            <li>Format: [Dim_min, Dim_max]</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)

# ============================================================================
# TAB 3: FORMULE DE CALCUL
# ============================================================================
with tab3:
    st.header("📐 Formule și Modele de Calcul")
    
    st.markdown("""
    <div class='info-box'>
    <h3>🔢 FORMULE PRINCIPALE</h3>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    ### 1️⃣ Calculul Dimensiunii Maxime
    """)
    
    st.markdown("""
    <div class='formula-box'>
    <strong>Dimensiune_maximă = Dimensiune_nominală + (Toleranță_dimensională / 2)</strong>
    
    Unde:
    • Dimensiune_nominală = valoarea de bază (intrare utilizator)
    • Toleranță_dimensională = valoare din tabelul ISO 2768-1
    
    Exemplu:
    Pentru Dimensiune = 50 mm, Clasa = m
    Toleranță_dimensională = 0.3 mm (din tabel pentru interval 30-120 mm)
    Dimensiune_maximă = 50 + (0.3/2) = 50 + 0.15 = 50.150 mm
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    ### 2️⃣ Calculul Dimensiunii Minime
    """)
    
    st.markdown("""
    <div class='formula-box'>
    <strong>Dimensiune_minimă = Dimensiune_nominală - (Toleranță_dimensională / 2)</strong>
    
    Unde:
    • Dimensiune_nominală = valoarea de bază (intrare utilizator)
    • Toleranță_dimensională = valoare din tabelul ISO 2768-1
    
    Exemplu:
    Pentru Dimensiune = 50 mm, Clasa = m
    Toleranță_dimensională = 0.3 mm
    Dimensiune_minimă = 50 - (0.3/2) = 50 - 0.15 = 49.850 mm
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    ### 3️⃣ Determinarea Toleranței Dimensionale
    """)
    
    st.markdown("""
    <div class='formula-box'>
    <strong>Toleranță_dimensională = LOOKUP(Dimensiune, Clasa_precizie, Tabel_ISO_2768_1)</strong>
    
    Algoritmul:
    1. Se identifică intervalul în care se încadrează dimensiunea
    2. Se selectează tabelul corespunzător clasei de precizie (f, m, c, v)
    3. Se extrage valoarea toleranței din intersecția interval-clasă
    
    Exemplu pentru clasa 'm' (medium):
    • Interval 30-120 mm → Toleranță = 0.3 mm
    • Interval 6-30 mm → Toleranță = 0.2 mm
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    ### 4️⃣ Determinarea Toleranței Geometrice
    """)
    
    st.markdown("""
    <div class='formula-box'>
    <strong>Toleranță_geometrică = LOOKUP(Dimensiune, Clasa_toleranță, Tabel_ISO_2768_2)</strong>
    
    Algoritmul:
    1. Se identifică intervalul în care se încadrează dimensiunea
    2. Se selectează tabelul corespunzător clasei de toleranță (H, K, L)
    3. Se extrage valoarea toleranței geometrice
    
    Exemplu pentru clasa 'H':
    • Interval 30-100 mm → Toleranță geometrică = 0.1 mm
    • Interval 10-30 mm → Toleranță geometrică = 0.05 mm
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    ### 5️⃣ Calculul Intervalului Permis
    """)
    
    st.markdown("""
    <div class='formula-box'>
    <strong>Interval_permis = [Dimensiune_minimă, Dimensiune_maximă]</strong>
    
    Reprezintă domeniul de valori acceptabile pentru piesa fabricată.
    Orice valoare măsurată în afara acestui interval este non-conformă.
    
    Exemplu:
    Interval_permis = [49.850, 50.150] mm
    </div>
    """, unsafe_allow_html=True)
    
    # Tabele ISO
    st.markdown("---")
    st.subheader("📊 Tabele de Referință ISO")
    
    tab_iso1, tab_iso2 = st.tabs(["ISO 2768-1 (Dimensionale)", "ISO 2768-2 (Geometrice)"])
    
    with tab_iso1:
        st.markdown("**Toleranțe dimensionale pentru dimensiuni liniare (mm)**")
        df_iso1 = pd.DataFrame({
            'Interval (mm)': ['0.5-3', '3-6', '6-30', '30-120', '120-400', '400-1000'],
            'Clasa f (fine)': [0.05, 0.05, 0.1, 0.15, 0.2, 0.3],
            'Clasa m (medium)': [0.1, 0.1, 0.2, 0.3, 0.5, 0.8],
            'Clasa c (coarse)': [0.2, 0.3, 0.5, 0.8, 1.2, 2.0],
            'Clasa v (very coarse)': [0.5, 0.5, 1.0, 1.5, 2.5, 4.0]
        })
        st.dataframe(df_iso1, use_container_width=True, hide_index=True)
    
    with tab_iso2:
        st.markdown("**Toleranțe geometrice - Rectitudine și Planitate (mm)**")
        df_iso2 = pd.DataFrame({
            'Interval (mm)': ['0-10', '10-30', '30-100', '100-300', '300-1000'],
            'Clasa H': [0.02, 0.05, 0.1, 0.2, 0.3],
            'Clasa K': [0.05, 0.1, 0.2, 0.4, 0.6],
            'Clasa L': [0.1, 0.2, 0.4, 0.8, 1.2]
        })
        st.dataframe(df_iso2, use_container_width=True, hide_index=True)

# ============================================================================
# TAB 4: ALGORITM
# ============================================================================
with tab4:
    st.header("🔄 Algoritm de Calcul")
    
    st.markdown("""
    <div class='info-box'>
    <h3>📋 PSEUDOCOD - Algoritm Principal</h3>
    </div>
    """, unsafe_allow_html=True)
    
    st.code("""
ALGORITM CalculTolerante
--------------------------

INPUT:
    dimensiune_nominala: REAL (40.0 - 80.0 mm)
    clasa_precizie: STRING ('f', 'm', 'c', 'v')
    clasa_toleranta_geometrica: STRING ('H', 'K', 'L')

OUTPUT:
    toleranta_dimensionala: REAL
    dimensiune_maxima: REAL
    dimensiune_minima: REAL
    toleranta_geometrica: REAL
    interval_permis: ARRAY[REAL]

CONSTANTE:
    TABEL_ISO_2768_1: DICT[STRING, DICT[TUPLE, REAL]]
    TABEL_ISO_2768_2: DICT[STRING, DICT[TUPLE, REAL]]

ÎNCEPUT

    // Pasul 1: Validare date de intrare
    DACĂ dimensiune_nominala < 40.0 SAU dimensiune_nominala > 80.0 ATUNCI
        RETURNEAZĂ "Eroare: Dimensiune în afara intervalului [40, 80] mm"
    SFÂRȘIT DACĂ
    
    DACĂ clasa_precizie NU ÎN ['f', 'm', 'c', 'v'] ATUNCI
        RETURNEAZĂ "Eroare: Clasa de precizie invalidă"
    SFÂRȘIT DACĂ
    
    DACĂ clasa_toleranta_geometrica NU ÎN ['H', 'K', 'L'] ATUNCI
        RETURNEAZĂ "Eroare: Clasa toleranță geometrică invalidă"
    SFÂRȘIT DACĂ

    // Pasul 2: Determinare toleranță dimensională
    toleranta_dimensionala ← GăseșteTolerațăDimensională(
        dimensiune_nominala, 
        clasa_precizie
    )
    
    // Pasul 3: Calcul dimensiune maximă
    dimensiune_maxima ← dimensiune_nominala + (toleranta_dimensionala / 2)
    
    // Pasul 4: Calcul dimensiune minimă
    dimensiune_minima ← dimensiune_nominala - (toleranta_dimensionala / 2)
    
    // Pasul 5: Determinare toleranță geometrică
    toleranta_geometrica ← GăseșteTolerațăGeometrică(
        dimensiune_nominala,
        clasa_toleranta_geometrica
    )
    
    // Pasul 6: Construire interval permis
    interval_permis ← [dimensiune_minima, dimensiune_maxima]
    
    // Pasul 7: Returnare rezultate
    RETURNEAZĂ {
        toleranta_dimensionala,
        dimensiune_maxima,
        dimensiune_minima,
        toleranta_geometrica,
        interval_permis
    }

SFÂRȘIT


FUNCȚIE GăseșteTolerațăDimensională(dimensiune: REAL, clasa: STRING): REAL
---------------------------------------------------------------------------
ÎNCEPUT
    tabel ← TABEL_ISO_2768_1[clasa]
    
    PENTRU FIECARE (interval_min, interval_max): valoare_toleranta ÎN tabel EXECUTĂ
        DACĂ interval_min ≤ dimensiune < interval_max ATUNCI
            RETURNEAZĂ valoare_toleranta
        SFÂRȘIT DACĂ
    SFÂRȘIT PENTRU
    
    // Dacă nu s-a găsit, returnează ultima valoare
    RETURNEAZĂ ultima_valoare_din_tabel
SFÂRȘIT


FUNCȚIE GăseșteTolerațăGeometrică(dimensiune: REAL, clasa: STRING): REAL
-------------------------------------------------------------------------
ÎNCEPUT
    tabel ← TABEL_ISO_2768_2[clasa]
    
    PENTRU FIECARE (interval_min, interval_max): valoare_toleranta ÎN tabel EXECUTĂ
        DACĂ interval_min ≤ dimensiune ≤ interval_max ATUNCI
            RETURNEAZĂ valoare_toleranta
        SFÂRȘIT DACĂ
    SFÂRȘIT PENTRU
    
    RETURNEAZĂ ultima_valoare_din_tabel
SFÂRȘIT
    """, language="text")
    
    st.markdown("---")
    
    st.markdown("""
    <div class='info-box'>
    <h3>📊 FLOWCHART - Diagrama de Flux</h3>
    </div>
    """, unsafe_allow_html=True)
    
    st.code("""
                          START
                            |
                            ↓
            ┌────────────────────────┐
            │   Citire Date Intrare:  │
            │   - dimensiune_nominala │
            │   - clasa_precizie      │
            │   - clasa_toleranta     │
            └──────────┬─────────────┘
                       |
                       ↓
            ┌────────────────────────┐
            │ Validare Date Intrare  │
            │ (40 ≤ dim ≤ 80)?      │
            └──────────┬─────────────┘
                 ┌──────┴──────┐
                 |             |
               DA|             |NU
                 ↓             ↓
          ┌──────────────┐  ┌──────────────┐
          │ Continuă     │  │ Afișare      │
          │              │  │ Eroare       │
          └──────┬───────┘  └──────┬───────┘
                 |                 |
                 ↓                 ↓
      ┌─────────────────────┐    STOP
      │ Caută în Tabelul    │
      │ ISO 2768-1          │
      │ toleranță_dim =     │
      │ f(dim, clasa)       │
      └─────────┬───────────┘
                |
                ↓
      ┌─────────────────────┐
      │ Calcul:             │
      │ dim_max = dim +     │
      │   (toleranță/2)     │
      └─────────┬───────────┘
                |
                ↓
      ┌─────────────────────┐
      │ Calcul:             │
      │ dim_min = dim -     │
      │   (toleranță/2)     │
      └─────────┬───────────┘
                |
                ↓
      ┌─────────────────────┐
      │ Caută în Tabelul    │
      │ ISO 2768-2          │
      │ toleranță_geom =    │
      │ f(dim, clasa)       │
      └─────────┬───────────┘
                |
                ↓
      ┌─────────────────────┐
      │ Afișare Rezultate:  │
      │ - dim_max           │
      │ - dim_min           │
      │ - toleranță_dim     │
      │ - toleranță_geom    │
      │ - interval_permis   │
      └─────────┬───────────┘
                |
                ↓
              STOP
""", language="text")
    
    st.markdown("---")
    
    st.markdown("""
    ### 🔑 Explicație Pași Algoritm:
    
    **1. Citire Date Intrare:** Se primesc parametrii necesari de la utilizator
    
    **2. Validare:** Se verifică dacă datele sunt în intervalele permise
    
    **3. Căutare Toleranță Dimensională:** Se parcurge tabelul ISO 2768-1 pentru a găsi toleranța corespunzătoare
    
    **4. Calcul Dimensiune Maximă:** Se aplică formula: dim_nominală + (toleranță/2)
    
    **5. Calcul Dimensiune Minimă:** Se aplică formula: dim_nominală - (toleranță/2)
    
    **6. Căutare Toleranță Geometrică:** Se parcurge tabelul ISO 2768-2
    
    **7. Afișare Rezultate:** Se prezintă toate valorile calculate utilizatorului
    """)

# ============================================================================
# TAB 5: EXEMPLU UTILIZARE
# ============================================================================
with tab5:
    st.header("💡 Exemplu Complet de Utilizare")
    
    st.markdown("""
    <div class='info-box'>
    <h3>📝 SCENARIUL: Calculul toleranțelor pentru o axă metalică</h3>
    <p>O companie produce axe metalice pentru ansamble mecanice. Este necesară verificarea
    conformității dimensiunilor fabricate cu toleranțele standard ISO.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Exemplu 1
    st.subheader("🔹 Exemplul 1: Piesă cu precizie medie")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("""
        **DATE DE INTRARE:**
        - **Dimensiune nominală:** 50.0 mm
        - **Clasa de precizie:** m (medium)
        - **Clasa toleranță geometrică:** H (înaltă)
        
        **CONTEXT:**
        Axă standard pentru transmisie, necesită precizie medie de fabricație.
        """)
    
    with col2:
        st.markdown("""
        **REZULTATE OBȚINUTE:**
        
        *Toleranțe Dimensionale:*
        - Toleranță: ±0.150 mm
        - Dimensiune maximă: 50.150 mm
        - Dimensiune minimă: 49.850 mm
        
        *Toleranțe Geometrice:*
        - Toleranță geometrică: 0.100 mm
        - Interval permis: [49.850, 50.150] mm
        """)
    
    st.markdown("""
    **INTERPRETARE:**
    - Piesa poate avea între 49.850 și 50.150 mm și este considerată conformă
    - Rectitudinea și planitatea nu trebuie să depășească 0.100 mm
    - Abaterea totală permisă este de 0.300 mm (±0.150 mm)
    """)
    
    st.markdown("---")
    
    # Exemplu 2
    st.subheader("🔹 Exemplul 2: Piesă de precizie înaltă")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("""
        **DATE DE INTRARE:**
        - **Dimensiune nominală:** 65.0 mm
        - **Clasa de precizie:** f (fine)
        - **Clasa toleranță geometrică:** H (înaltă)
        
        **CONTEXT:**
        Componentă de precizie pentru echipamente optice.
        """)
    
    with col2:
        st.markdown("""
        **REZULTATE OBȚINUTE:**
        
        *Toleranțe Dimensionale:*
        - Toleranță: ±0.075 mm
        - Dimensiune maximă: 65.075 mm
        - Dimensiune minimă: 64.925 mm
        
        *Toleranțe Geometrice:*
        - Toleranță geometrică: 0.100 mm
        - Interval permis: [64.925, 65.075] mm
        """)
    
    st.markdown("""
    **INTERPRETARE:**
    - Toleranțe mai strânse datorită clasei 'f' (fine)
    - Ideal pentru piese care necesită asamblare de precizie
    - Abaterea totală permisă: 0.150 mm (±0.075 mm)
    """)
    
    st.markdown("---")
    
    # Exemplu 3
    st.subheader("🔹 Exemplul 3: Piesă standard industrială")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("""
        **DATE DE INTRARE:**
        - **Dimensiune nominală:** 75.0 mm
        - **Clasa de precizie:** c (coarse)
        - **Clasa toleranță geometrică:** K (medie)
        
        **CONTEXT:**
        Piesă pentru construcții metalice, nu necesită precizie ridicată.
        """)
    
    with col2:
        st.markdown("""
        **REZULTATE OBȚINUTE:**
        
        *Toleranțe Dimensionale:*
        - Toleranță: ±0.400 mm
        - Dimensiune maximă: 75.400 mm
        - Dimensiune minimă: 74.600 mm
        
        *Toleranțe Geometrice:*
        - Toleranță geometrică: 0.200 mm
        - Interval permis: [74.600, 75.400] mm
        """)
    
    st.markdown("""
    **INTERPRETARE:**
    - Toleranțe mai largi, potrivite pentru piese standard
    - Mai economic de fabricat datorită cerințelor mai relaxate
    - Abaterea totală permisă: 0.800 mm (±0.400 mm)
    """)
    
    st.markdown("---")
    
    # Studiu de caz
    st.subheader("📊 Studiu de Caz: Comparație între clase")
    
    df_comparatie = pd.DataFrame({
        'Parametru': ['Dimensiune nominală', 'Clasa', 'Toleranță ±', 'Dim. Max', 'Dim. Min', 'Interval total'],
        'Precizie Fină (f)': ['60 mm', 'f', '±0.075 mm', '60.075 mm', '59.925 mm', '0.150 mm'],
        'Precizie Medie (m)': ['60 mm', 'm', '±0.150 mm', '60.150 mm', '59.850 mm', '0.300 mm'],
        'Precizie Grosieră (c)': ['60 mm', 'c', '±0.400 mm', '60.400 mm', '59.600 mm', '0.800 mm']
    })
    
    st.dataframe(df_comparatie, use_container_width=True, hide_index=True)
    
    st.success("""
    **💡 Concluzie:** Alegerea clasei de precizie depinde de:
    - Funcționalitatea piesei în ansamblu
    - Costul de fabricație
    - Tipul procesului de prelucrare disponibil
    - Cerințele de calitate ale produsului final
    """)

# ============================================================================
# TAB 6: DOCUMENTAȚIE
# ============================================================================
with tab6:
    st.header("📚 Documentație Completă")
    
    # Variabilă pentru data curentă
    data_curenta = datetime.now().strftime('%d.%m.%Y')
    
    st.markdown(f"""
    ### 📖 Descrierea Limbajului Python
    
    **Python** este un limbaj de programare interpretat, de nivel înalt, cu tipizare dinamică.
    
    **Caracteristici principale:**
    - **Sintaxă clară și ușor de citit** - Cod similar cu limbajul natural
    - **Tipizare dinamică** - Nu este necesară declararea tipurilor de variabile
    - **Orientat pe obiecte** - Suportă programare OOP
    - **Biblioteci extinse** - Ecosistem vast de pachete și framework-uri
    - **Multiplatoră** - Funcționează pe Windows, Linux, macOS
    - **Interpretat** - Nu necesită compilare
    
    **Versiunea utilizată:** Python 3.8+
    
    **Framework utilizat:** Streamlit
    - Framework open-source pentru crearea rapidă de aplicații web
    - Ideal pentru aplicații de data science și ML
    - Interfață reactivă și interactivă
    
    ---
    
    ### 🛠️ Tehnologii și Biblioteci Utilizate
    
    **1. Streamlit** (`streamlit`)
    - Creare interfață utilizator web
    - Componente interactive (butoane, selectoare, input-uri)
    - Vizualizare date în timp real
    
    **2. Pandas** (`pandas`)
    - Manipulare și analiză date
    - Creare tabele și dataframe-uri
    - Export date în diferite formate
    
    **3. NumPy** (`numpy`)
    - Calcule matematice eficiente
    - Operații pe array-uri
    
    **4. Python Standard Library**
    - `datetime` - Manipulare date și timp
    - `io` - Operații I/O
    - `math` - Funcții matematice
    
    ---
    
    ### 📋 Standarde Aplicate
    
    **ISO 2768-1:1989**
    - *Titlu:* Toleranțe generale - Partea 1: Toleranțe pentru dimensiuni liniare și unghiulare fără indicație individuală de toleranță
    - *Scop:* Definește toleranțele standard pentru dimensiuni nelimitate
    - *Clase:* f (fine), m (medium), c (coarse), v (very coarse)
    
    **ISO 2768-2:1989**
    - *Titlu:* Toleranțe generale - Partea 2: Toleranțe geometrice pentru caracteristici fără indicație individuală de toleranță
    - *Scop:* Definește toleranțele pentru caracteristici geometrice
    - *Clase:* H, K, L
    
    ---
    
    ### 🎯 Funcționalități Implementate
    
    ✅ **Calculator interactiv** cu validare date intrare
    ✅ **Aplicare standard ISO 2768-1 și ISO 2768-2**
    ✅ **Calcul automat** al tuturor parametrilor
    ✅ **Vizualizare rezultate** prin tabele și metrici
    ✅ **Export raport** în format text
    ✅ **Documentație completă** integrată
    ✅ **Exemple practice** de utilizare
    ✅ **Algoritm** prezentat ca pseudocod și flowchart
    ✅ **Formule matematice** detaliate
    
    ---
    
    ### 📚 Bibliografie
    
    1. **ISO 2768-1:1989** - General tolerances - Part 1: Tolerances for linear and angular dimensions without individual tolerance indications
    
    2. **ISO 2768-2:1989** - General tolerances - Part 2: Geometrical tolerances for features without individual tolerance indications
    
    3. **Python Documentation** - Official Python 3 Documentation
    
    4. **Streamlit Documentation** - Streamlit Library Documentation
    
    5. **Pandas Documentation** - Pandas Library Documentation
    
    6. **Geometric Dimensioning and Tolerancing** - ASME Y14.5-2018
    
    7. **Engineering Drawing and Design** - David A. Madsen, David P. Madsen
    
    8. **Manufacturing Processes for Engineering Materials** - Serope Kalpakjian, Steven Schmid
    
    ---
    
    ### 👨‍💻 Informații Aplicație
    
    **Versiune:** 1.0.0
    **Data creării:** {data_curenta}
    **Autor:** Calculator Toleranțe Geometrice
    **Limbaj:** Python 3.8+
    **Framework:** Streamlit
    **Standarde:** ISO 2768-1, ISO 2768-2
    
    ---
    
    ### 🔐 Limitări și Restricții
    
    - Interval dimensiuni: **40.0 - 80.0 mm**
    - Standarde: Doar **ISO 2768-1 și ISO 2768-2**
    - Tipuri toleranțe geometrice: **Rectitudine, Planitate, Paralelism**
    - Clase precizie: **f, m, c, v**
    - Clase toleranță geometrică: **H, K, L**
    
    ---
    
    ### 📞 Suport și Contact
    
    Pentru întrebări sau sugestii de îmbunătățire a aplicației, vă rugăm să contactați echipa de dezvoltare.
    
    **Notă:** Această aplicație este destinată scopurilor educaționale și de calcul rapid.
    Pentru aplicații industriale critice, consultați standardele ISO complete și un inginer specialist.
    """, unsafe_allow_html=True)
    
    st.success("✅ Documentația completă este disponibilă în această secțiune")

# ============================================================================
# SIDEBAR
# ============================================================================
with st.sidebar:
    st.image("https://via.placeholder.com/300x100/667eea/ffffff?text=ISO+2768", use_container_width=True)
    
    st.markdown("---")
    
    st.header("ℹ️ Ghid Rapid")
    st.markdown("""
    **Pași de utilizare:**
    1. 📏 Introduceți dimensiunea (40-80 mm)
    2. 🎯 Selectați clasa de precizie
    3. ⚙️ Selectați clasa toleranță geometrică
    4. 🔍 Apăsați "Calculează"
    5. 📥 Descărcați raportul (opțional)
    
    **Tabs disponibile:**
    - 🏠 Calculator - Aplicația principală
    - 📋 Date I/O - Descriere intrări/ieșiri
    - 📐 Formule - Modele de calcul
    - 🔄 Algoritm - Pseudocod și flowchart
    - 💡 Exemple - Cazuri practice
    - 📚 Documentație - Info complete
    """)
    
    st.markdown("---")
    
    st.info("""
    **📌 Notă Importantă:**
    
    Rezultatele sunt conforme cu:
    - ISO 2768-1:1989
    - ISO 2768-2:1989
    
    Aplicația este destinată scopurilor educaționale și de calcul rapid.
    """)
    
    st.markdown("---")
    st.caption("v1.0.0 | © 2024 | Calculat Toleranțe ISO")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray; padding: 20px;'>
    <p><strong>Calculator Toleranțe Geometrice și Dimensionale</strong></p>
    <p>Conform standardelor ISO 2768-1 & ISO 2768-2</p>
    <p><small>Dezvoltat cu Python și Streamlit</small></p>
</div>
""", unsafe_allow_html=True)