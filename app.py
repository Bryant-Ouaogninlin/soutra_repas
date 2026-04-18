import streamlit as st
import google.generativeai as genai
from PIL import Image
import folium
from streamlit_folium import st_folium

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(page_title="Soutra Repas", page_icon="🤝", layout="centered")

# --- BASE DE DONNÉES SIMULÉE (Session State) ---
# Permet de garder les dons en mémoire pendant que l'application tourne
if 'dons' not in st.session_state:
    st.session_state.dons = [
        {"id": 1, "lat": 5.3364, "lon": -4.0267, "desc": "Cagette de Tomates - Plateau"}
    ]

st.title("🤝 Soutra Repas")
st.write("Le pont technologique contre le gaspillage alimentaire.")

# --- NAVIGATION VIA ONGLETS ---
tab1, tab2, tab3 = st.tabs(["🗺️ Carte des Dons", "📸 Faire un Don (IA)", "👤 Profil ONG"])

# --- ONGLET 1 : LA CARTE ---
with tab1:
    st.subheader("Points de retrait disponibles (Abidjan)")
    
    # Création de la carte centrée sur Abidjan
    m = folium.Map(location=[5.3453, -4.0244], zoom_start=12)
    
    # Ajout des marqueurs pour chaque don
    for don in st.session_state.dons:
        folium.Marker(
            [don['lat'], don['lon']], 
            popup=don['desc'], 
            icon=folium.Icon(color="green", icon="info-sign")
        ).add_to(m)
    
    # Affichage de la carte dans Streamlit
    st_folium(m, width=700, height=400)
    st.info("Cliquez sur un marqueur vert pour voir la nourriture disponible.")

# --- ONGLET 2 : CAMÉRA ET IA GEMINI ---
with tab2:
    st.subheader("Analyser et publier un invendu")
    st.write("Prenez une photo de l'aliment. Notre IA Google Gemini vérifiera s'il est consommable.")
    
    # Champ pour mettre votre clé API (à masquer en production)
    api_key = st.text_input("Clé API Google Gemini", type="password")
    
    # Accès à la caméra de l'ordinateur ou du téléphone
    photo = st.camera_input("Prendre une photo de la nourriture")
    
    if photo and api_key:
        if st.button("Lancer l'analyse IA"):
            with st.spinner("Analyse Gemini en cours..."):
                try:
                    # Configuration de Gemini
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel('gemini-1.5-flash')
                    
                    # Lecture de l'image
                    img = Image.open(photo)
                    
                    # Prompt pour l'IA
                    prompt = "Tu es un expert en sécurité alimentaire. Analyse cet aliment. Est-il consommable pour un don ? Réponds obligatoirement en commençant par 'OUI' ou 'NON', suivi d'une très brève explication et du nom de l'aliment."
                    
                    response = model.generate_content([prompt, img])
                    resultat = response.text
                    
                    # Logique conditionnelle basée sur la réponse de l'IA
                    if "OUI" in resultat.upper():
                        st.success(f"✅ Don Validé par l'IA : {resultat}")
                        # Ajout d'un nouveau point sur la carte (simulé à Cocody)
                        st.session_state.dons.append(
                            {"id": len(st.session_state.dons)+1, "lat": 5.3599, "lon": -3.9893, "desc": f"Nouveau Don validé !"}
                        )
                        st.balloons() # Petite animation de victoire
                    else:
                        st.error(f"❌ Don Refusé : {resultat}")
                        st.warning("Pour des raisons sanitaires, cet aliment ne peut pas être donné.")
                        
                except Exception as e:
                    st.error(f"Erreur avec l'API Gemini : {e}")

# --- ONGLET 3 : PROFIL ---
with tab3:
    st.subheader("Orphelinat de Bingerville")
    st.write("🟢 Compte ONG Vérifié")
    col1, col2 = st.columns(2)
    col1.metric(label="Repas sauvés ce mois", value="145", delta="+12")
    col2.metric(label="Économies réalisées (FCFA)", value="75 000")
